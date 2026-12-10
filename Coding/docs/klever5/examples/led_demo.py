"""Временная заливка LED-ленты или адресная команда для первого светодиода."""

import argparse
import time

from clover2 import Clover2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first-only", action="store_true", help="Зажечь только первый LED")
    args = parser.parse_args()

    drone = Clover2("example_led_demo")
    led = drone.led()
    color = (32, 96, 0)

    if args.first_only:
        count = led.led_count
        if not count:
            raise RuntimeError("Длина LED-ленты недоступна или равна нулю")
        colors = [(0, 0, 0)] * count
        colors[0] = color
        try:
            led.send_frame(colors, brightness=0.5)
            time.sleep(2.0)
        finally:
            led.clear()
    else:
        led.solid_color(*color, duration=2.0)


if __name__ == "__main__":
    main()
