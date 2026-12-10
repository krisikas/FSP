"""Квадрат со стороной 0,5 м в системе карты. Только для симулятора."""

import math

from clover2 import Clover2


def main():
    drone = Clover2("example_square_flight")
    start = drone.get_position("map")
    if start is None or not all(math.isfinite(value) for value in (start.x, start.y, start.z)):
        raise RuntimeError("Поза модели в map недоступна")

    side = 0.5
    flight_z = start.z + 0.5
    # Сначала подъём над стартом, затем четыре стороны и возврат над старт.
    offsets = [(0.0, 0.0), (side, 0.0), (side, side), (0.0, side), (0.0, 0.0)]
    try:
        for dx, dy in offsets:
            x = start.x + dx
            y = start.y + dy
            reached = drone.navigate_wait(
                frame_id="map", x=x, y=y, z=flight_z, speed=0.4
            )
            if reached is False:
                raise RuntimeError(f"Clover2 вернул False для цели {(x, y, flight_z)}")
    finally:
        if drone.land() is False:
            raise RuntimeError("Clover2 вернул False при запросе посадки")


if __name__ == "__main__":
    main()
