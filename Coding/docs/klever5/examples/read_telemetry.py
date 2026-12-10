"""Чтение режима PX4, состояния arm и позы в выбранном фрейме."""

import argparse

from clover2 import Clover2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frame", default="map", help="Фрейм TF, например odom")
    args = parser.parse_args()

    drone = Clover2("example_read_telemetry")
    print("Состояние arm:", drone.is_armed())
    print("Режим PX4:", drone.flight_mode())

    pose = drone.get_position(args.frame)
    if pose is None:
        raise RuntimeError(f"Поза в {args.frame} недоступна. Проверь TF до base_link.")
    print(f"Положение в {args.frame}, м: x={pose.x:.3f}, y={pose.y:.3f}, z={pose.z:.3f}")
    print(
        f"Ориентация, рад: roll={pose.roll:.3f}, "
        f"pitch={pose.pitch:.3f}, yaw={pose.yaw:.3f}"
    )


if __name__ == "__main__":
    main()
