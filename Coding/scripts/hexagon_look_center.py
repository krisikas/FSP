"""Полёт по шестиугольнику в симуляторе Klever 5.

На каждом сегменте дрон смотрит носом в центр маршрута:
yaw вычисляется как atan2(cy - y, cx - x), где (cx, cy) — центр.

Запуск из двух терминалов (оба внутри гостевой Linux / Dev Container):
  A: ros2 launch clover2_sim gz_simple.launch.py
  B: python3 scripts/hexagon_look_center.py
"""
import math

from clover2 import Clover2


def hexagon_waypoints(cx, cy, radius, z):
    """Полный оборот на N=6 углов. Последняя точка повторяет первую для замыкания."""
    points = []
    for i in range(7):  # 6 вершин + повтор первой точки (замыкание маршрута)
        angle = i * 2 * math.pi / 6
        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        yaw = math.atan2(cy - y, cx - x)  # носом в центр
        points.append((x, y, z, yaw))
    return points


def main():
    drone = Clover2("klever5_hexagon_center")

    center_x, center_y = 2.0, 2.0   # центр маршрута в координатах map (метры)
    radius = 1.5                    # радиус шестиугольника
    z = 1.0                         # одинаковая высота, маршрут горизонтальный
    speed = 0.4                     # м/с

    try:
        for x, y, z_point, yaw in hexagon_waypoints(center_x, center_y, radius, z):
            reached = drone.navigate_wait(
                frame_id="map", x=x, y=y, z=z_point, yaw=yaw, speed=speed
            )
            if reached is False:
                raise RuntimeError(
                    f"Цель не достигнута: ({x:.2f}, {y:.2f}), yaw={yaw:.2f}"
                )
            print(f"Точка достигнута: x={x:.2f} y={y:.2f} z={z_point} yaw={math.degrees(yaw):.1f}°")
    finally:
        if drone.land() is False:
            print("Clover2 не подтвердил запрос посадки")


if __name__ == "__main__":
    main()
