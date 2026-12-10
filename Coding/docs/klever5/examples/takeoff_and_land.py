"""Подъём на 0,5 м и посадка. Запускать только в симуляторе."""

from clover2 import Clover2


def main():
    drone = Clover2("example_takeoff_and_land")
    try:
        reached = drone.navigate_wait(frame_id="base_link", z=0.5, speed=0.5)
        if reached is False:
            raise RuntimeError("Clover2 вернул False при запросе подъёма")
    finally:
        if drone.land() is False:
            raise RuntimeError("Clover2 вернул False при запросе посадки")


if __name__ == "__main__":
    main()
