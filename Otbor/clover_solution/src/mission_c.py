# Миссия C для ROS 2 Jazzy / Clover2. Комментарии добавлены без изменения выполненной логики.
import argparse
from collections import Counter, deque
import math
import sys
import time

import cv2
import numpy as np

# Точки посадки из условия заданы в системе карты ArUco map.
DESTINATIONS={'red': (0.0, 0.0), 'blue': (0.0, 3.0), 'yellow': (3.0, 3.0)}

# Определяет наиболее подходящий цветной круг на одном BGR-кадре.
# Возвращает red/yellow/blue либо None; координаты метки отсюда не вычисляются.
def find_color(image):
    # HSV разделяет оттенок и яркость; красный занимает два интервала возле границ шкалы.
    hsv=cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    ranges={
        'red': [((0, 90, 50), (10, 255, 255)), ((170, 90, 50), (179, 255, 255))],
        'yellow': [((18, 90, 50), (38, 255, 255))],
        'blue': [((95, 90, 50), (135, 255, 255))]
    }
    best=None
    best_score=0
    h,w=image.shape[:2]
    # Морфологическое открытие удаляет мелкие одиночные пятна.
    kernel=np.ones((3,3), np.uint8)
    for color,limits in ranges.items():
        mask=np.zeros((h,w), np.uint8)
        for low,high in limits:
            mask=cv2.bitwise_or(mask, cv2.inRange(hsv, np.array(low), np.array(high)))
        mask=cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        contours,_=cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for contour in contours:
            area=cv2.contourArea(contour)
            perimeter=cv2.arcLength(contour, True)
            # Отбрасываем слишком маленькие и чрезмерно большие объекты.
            if area<35 or area>0.15*h*w or perimeter==0:
                continue
            # Для круга 4*pi*площадь/периметр² близко к единице.
            # Дополнительно проверяем пропорции и заполнение описанной окружности.
            circularity=4*math.pi*area/(perimeter*perimeter)
            x,y,bw,bh=cv2.boundingRect(contour)
            if circularity<0.72 or not 0.65<bw/bh<1.5:
                continue
            _,radius=cv2.minEnclosingCircle(contour)
            if radius==0 or area/(math.pi*radius*radius)<0.72:
                continue
            moments=cv2.moments(contour)
            cx=moments['m10']/moments['m00']
            cy=moments['m01']/moments['m00']
            # Исключаем объекты далеко от центра, в том числе детали дрона по краям кадра.
            if abs(cx-w/2)>0.35*w or abs(cy-h/2)>0.35*h:
                continue
            distance=((cx-w/2)/w)**2+((cy-h/2)/h)**2
            # Из оставшихся кругов предпочитаем крупный, круглый и близкий к центру.
            score=area*circularity/(1+12*distance)
            if score>best_score:
                best_score=score
                best=color
    return best

# Подтверждаем цвет по минимум пяти наблюдениям среди семи свежих кадров.
# Повторная выдача того же кадра камерой не считается новым наблюдением.
def recognize(read_frame, timeout=15):
    deadline=time.monotonic()+timeout
    history=deque(maxlen=7)
    previous_stamp=None
    while time.monotonic()<deadline:
        stamp,image=read_frame()
        if stamp==previous_stamp:
            time.sleep(0.05)
            continue
        previous_stamp=stamp
        color=find_color(image)
        history.append(color)
        if len(history)==7:
            winner,count=Counter(history).most_common(1)[0]
            if winner is not None and count>=5:
                return winner
        time.sleep(0.1)
    raise RuntimeError('Cannot recognize the marker reliably')

# Навигация Clover2 асинхронная: ждём завершения action не более 90 секунд.
# При исключении или прерывании явно отменяем цель — timeout сам её не отменяет.
def fly(drone, frame, **coordinates):
    print('Navigate:',frame,coordinates,flush=True)
    task=drone.navigate(frame_id=frame, speed=0.4, **coordinates)
    try:
        if not task.wait(timeout=90):
            raise RuntimeError('Navigation failed')
        print('Arrived:',frame,coordinates,flush=True)
    # В том числе обрабатываем Ctrl+C. В этой функции отменяется текущая навигационная цель.
    except BaseException:
        task.cancel()
        raise

# Команда land лишь запускает посадку. Ждём двух секунд непрерывного disarmed.
# Это подтверждение через состояние PX4, а не только успешный ответ команды.
def land_and_wait(drone, timeout=60):
    if not drone.land():
        raise RuntimeError('Landing command was rejected')
    deadline=time.monotonic()+timeout
    landed_since=None
    while time.monotonic()<deadline:
        if not drone.is_armed():
            if landed_since is None:
                landed_since=time.monotonic()
            if time.monotonic()-landed_since>=2:
                return
        else:
            landed_since=None
        time.sleep(0.2)
    raise RuntimeError('Landing has not finished: drone is still armed')

# На земле камера слишком близко к ArUco: map может появиться лишь после взлёта.
def wait_map(drone, timeout=30):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        try:
            pose=drone.get_position('map')
            if all(math.isfinite(v) for v in (pose.x,pose.y,pose.z)):
                print('Map localization:',pose,flush=True)
                return
        except Exception:
            pass
        time.sleep(0.2)
    raise RuntimeError('Map localization did not appear after takeoff')

# Последовательность по условию: запись -> взлёт -> метка -> цвет -> цель -> посадка -> ZIP.
def mission(drone, recorder, read_color, publish, marker_x, marker_y, height):
    attempted_takeoff=False
    try:
        # До подтверждения начала записи полёт не начинается.
        recorder.start()
        attempted_takeoff=True
        # Первый подъём выполняется относительно корпуса; глобальная карта ещё не обязательна.
        fly(drone, 'base_link', z=height)
        if not drone.is_armed():
            raise RuntimeError('Takeoff finished without an armed state')
        wait_map(drone)
        fly(drone, 'map', x=marker_x, y=marker_y, z=height)
        time.sleep(2)
        color=read_color()
        if color not in DESTINATIONS:
            raise RuntimeError('Unknown marker color')
        print('Recognized marker:',color,flush=True)
        # Публикуем результат именно распознавания камеры, не цвет из файла мира.
        publish(color)
        time.sleep(2)
        x,y=DESTINATIONS[color]
        fly(drone, 'map', x=x, y=y, z=height)
        time.sleep(2)
        land_and_wait(drone)
        time.sleep(2)
    except BaseException:
        if attempted_takeoff:
            try:
                land_and_wait(drone)
            except Exception as error:
                print('Emergency landing failed:', error, file=sys.stderr)
        raise
    # Если запись могла начаться, пытаемся завершить её и при неуспехе миссии.
    # Ошибка финализации не должна скрывать исходную причину сбоя.
    finally:
        if recorder.active:
            handling_error=sys.exc_info()[0] is not None
            try:
                archive=recorder.stop()
                print('Recorder ZIP:', archive)
            except Exception as error:
                if not handling_error:
                    raise
                print('Cannot finalize recording:', error, file=sys.stderr)

# CLI принимает проверенные координаты метки в map и высоту (по умолчанию 1 м).
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--marker-x', type=float, required=True)
    parser.add_argument('--marker-y', type=float, required=True)
    parser.add_argument('--height', type=float, default=1.0)
    args=parser.parse_args()
    if not all(math.isfinite(v) for v in (args.marker_x, args.marker_y, args.height)):
        parser.error('Coordinates must be finite')
    if not (0<=args.marker_x<=3 and 0<=args.marker_y<=3 and 0.5<=args.height<=1.5):
        parser.error('Expected marker coordinates in map [0,3], height in [0.5,1.5]')

    # ROS-импорты отложены до main: функции обработки изображения можно проверять без ROS.
    from clover2 import Clover2
    from cv_bridge import CvBridge
    from rclpy.parameter import Parameter
    from std_msgs.msg import String
    from std_srvs.srv import Trigger

    # Clover2 создаёт ROS-ноду и фоновый поток обработки callback.
    # Поэтому ожидание future ниже не запускает второй executor для той же ноды.
    drone=Clover2('fsp_mission_c')
    drone.set_parameters([Parameter('use_sim_time', value=True)])
    publisher=drone.create_publisher(String, '/fsp/marker/color', 10)
    current_color=[None]

    # Сохраняем распознанный цвет; таймер повторяет его публикацию каждые 0.5 с.
    def publish(color=None):
        if color is not None:
            current_color[0]=color
        if current_color[0] is not None:
            publisher.publish(String(data=current_color[0]))

    timer=drone.create_timer(0.5, publish)
    camera=drone.camera('main_camera')
    if camera is None:
        raise RuntimeError('Main camera is unavailable')
    bridge=CvBridge()

    # Возвращаем временную метку ROS и изображение OpenCV в BGR8.
    def read_frame():
        message=camera.get_image_msg(timeout=3.0)
        stamp=(message.header.stamp.sec, message.header.stamp.nanosec)
        return stamp,bridge.imgmsg_to_cv2(message, desired_encoding='bgr8')

    # Клиенты штатных сервисов Trigger. Сам ZIP создаёт установленный рекордер.
    class Recorder:
        def __init__(self):
            self.active=False
            self.start_client=drone.create_client(Trigger, '/fsp/bag/start')
            self.stop_client=drone.create_client(Trigger, '/fsp/bag/stop')

        # Ждём ответ в фоново обслуживаемой ноде. success=false считается ошибкой.
        def call(self, client, timeout):
            if not client.wait_for_service(timeout_sec=10):
                raise RuntimeError('Recorder service is unavailable: '+client.srv_name)
            future=client.call_async(Trigger.Request())
            deadline=time.monotonic()+timeout
            while not future.done() and time.monotonic()<deadline:
                time.sleep(0.05)
            if not future.done():
                raise RuntimeError('Recorder response timed out')
            result=future.result()
            if result is None or not result.success:
                if result is not None and client is self.start_client:
                    self.active=False
                raise RuntimeError('Recorder refused: '+(result.message if result else 'no response'))
            return result.message

        def start(self):
            if not self.start_client.wait_for_service(timeout_sec=10):
                raise RuntimeError('fsp_bag_recorder must be started first')
            # Если ответ start потеряется по таймауту, запись всё равно могла начаться; finally вызовет stop.
            self.active=True
            path=self.call(self.start_client, 30)
            print('Recording started:', path)

        def stop(self):
            path=self.call(self.stop_client, 180)
            self.active=False
            return path

    # Перед началом записи проверяем одометрию и доступность камеры.
    # Не требуем map до взлёта: при старте на земле полная ArUco-метка не видна.
    deadline=time.monotonic()+30
    while True:
        try:
            position=drone.get_position('odom')
            if not all(math.isfinite(v) for v in (position.x, position.y, position.z)):
                raise RuntimeError('Invalid odometry position')
            read_frame()
            break
        except Exception:
            if time.monotonic()>=deadline:
                raise RuntimeError('No odometry or camera frames')
            time.sleep(0.2)

    mission(drone, Recorder(), lambda: recognize(read_frame), publish,
            args.marker_x, args.marker_y, args.height)
    drone.destroy_timer(timer)

if __name__=='__main__':
    main()
