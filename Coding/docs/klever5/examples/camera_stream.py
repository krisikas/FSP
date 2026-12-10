"""Получение первых пяти ROS-сообщений Image через callback."""

import argparse
from threading import Event

from clover2 import Clover2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera", default="main_camera", help="Имя камеры в Clover2")
    args = parser.parse_args()

    received = 0
    target = 5
    complete = Event()

    def on_image(msg):
        nonlocal received
        if complete.is_set():
            return
        received += 1
        stamp = msg.header.stamp
        print(
            f"{received}/{target}: {msg.width} × {msg.height}, "
            f"{msg.encoding}, t={stamp.sec}.{stamp.nanosec:09d}"
        )
        if received == target:
            complete.set()

    drone = Clover2("example_camera_stream")
    camera = drone.camera(args.camera)
    camera.stream_msg(on_image)
    if not complete.wait(timeout=10.0):
        raise RuntimeError(f"За 10 с получено {received} из {target} кадров. Проверь топик и QoS.")


if __name__ == "__main__":
    main()
