"""Inspect the installed Clover2 SDK without creating a ROS node."""

import inspect

import clover2
from clover2 import Clover2


METHODS = (
    "arm",
    "disarm",
    "is_armed",
    "flight_mode",
    "get_position",
    "navigate",
    "navigate_wait",
    "land",
    "camera",
    "led",
    "display",
)


def main():
    print(f"clover2: {clover2.__file__}")
    print(f"Clover2: {inspect.getfile(Clover2)}")
    for name in METHODS:
        method = getattr(Clover2, name, None)
        if method is None:
            print(f"{name}: отсутствует на классе, проверь делегирование в исходнике")
            continue
        try:
            signature = str(inspect.signature(method))
        except (TypeError, ValueError):
            signature = " (сигнатуру см. в исходнике)"
        print(f"{name}{signature}")


if __name__ == "__main__":
    main()
