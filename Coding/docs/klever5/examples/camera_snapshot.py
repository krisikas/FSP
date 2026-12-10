"""Получение BGR-кадра и калибровки, запись PNG и чтение QR по запросу."""

import argparse

from clover2 import Clover2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera", default="main_camera", help="Имя камеры в Clover2")
    parser.add_argument("--output", help="Путь для сохранения, например frame.png")
    parser.add_argument("--qr", action="store_true", help="Попробовать прочитать QR")
    args = parser.parse_args()

    if args.output or args.qr:
        import cv2

    drone = Clover2("example_camera_snapshot")
    camera = drone.camera(args.camera)
    frame = camera.get_image("bgr8")
    if frame is None:
        raise RuntimeError(f"Камера {args.camera} не вернула кадр")
    height, width = frame.shape[:2]
    print(f"Кадр {width} × {height}, bgr8")

    info = camera.get_camera_info()
    if info is None:
        print("Калибровка недоступна")
    else:
        print(f"Разрешение в CameraInfo: {info.width} × {info.height}")
        print("Матрица камеры K:", list(info.k))
        print("Коэффициенты дисторсии D:", list(info.d))

    if args.output:
        if not cv2.imwrite(args.output, frame):
            raise RuntimeError(f"Не удалось сохранить кадр в {args.output}")
        print(f"Кадр сохранён в {args.output}")
    if args.qr:
        text, _, _ = cv2.QRCodeDetector().detectAndDecode(frame)
        print(f"QR: {text}" if text else "QR-код в кадре не прочитан")


if __name__ == "__main__":
    main()
