"""Отправка тестового кадра mono8 с белой линией на дисплей."""

import numpy as np
from clover2 import Clover2


def main():
    drone = Clover2("example_display_demo")
    display = drone.display()
    if display is None or not display.valid:
        raise RuntimeError("Драйвер дисплея недоступен")
    if "mono8" not in display.supported_encodings:
        raise RuntimeError("Дисплей не поддерживает mono8")

    image = np.zeros((display.height, display.width), dtype=np.uint8)
    image[display.height // 2, :] = 255
    display.send_cv_image(image, encoding="mono8")


if __name__ == "__main__":
    main()
