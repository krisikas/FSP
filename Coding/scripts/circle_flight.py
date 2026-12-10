#!/usr/bin/env python3
"""Полёт по кругу в зоне ArUco-меток (симулятор).

Сценарий: взлёт на заданную высоту относительно текущего положения,
один полный круг по окружности в системе координат карты `map`,
затем посадка.

Перед запуском проверь TF: ros2 run tf2_ros tf2_echo map base_link
Центр круга можно получить из фрейма маркера 0:
    ros2 run tf2_ros tf2_echo map map_aruco_0
"""

import math

from clover2 import Clover2


def make_circle_waypoints(cx, cy, r, n_points=16, z=1.5):
    """Tочки окружности в координатах карты + рыскание на центр."""
    waypoints = []
    for i in range(n_points):
        angle = 2 * math.pi * i / n_points
        x = cx + r * math.cos(angle)
        y = cy + r * math.sin(angle)
        # Смотреть в центр круга: yaw = atan2(cy - y, cx - x)
        yaw = math.atan2(cy - y, cx - x)
        waypoints.append((x, y, z, yaw))
    # Повтор первой точки для полного замыкания маршрута
    waypoints.append(waypoints[0])
    return waypoints


def take_off(drone, height=1.5):
    """Взлёт относительно текущего положения (корпус, не карта)."""
    reached = drone.navigate_wait(frame_id="base_link", z=height, speed=0.4)
    if reached is False:
        raise RuntimeError("Clover2 не подтвердил взлёт")


def follow_circle(drone, waypoints, speed=0.4):
    for x, y, z, yaw in waypoints:
        reached = drone.navigate_wait(
            frame_id="map", x=x, y=y, z=z, yaw=yaw, speed=speed
        )
        if reached is False:
            raise RuntimeError(f"Цель не достигнута: {(x, y, z)}")


def main():
    # Замени на координаты своего маркера/центра зоны в map.
    cx = 0.0
    cy = 0.0
    r = 1.5          # радиус круга, м — проверь границы мира
    climb = 1.5      # высота взлёта от текущего положения, м
    z = climb        # та же абсолютная высота на круге (старт с земли)

    drone = Clover2("klever5_sim_circle")
    try:
        take_off(drone, height=climb)
        waypoints = make_circle_waypoints(cx, cy, r, n_points=16, z=z)
        follow_circle(drone, waypoints)
    finally:
        # Посадка всегда в конце; disarm() для завершения полёта не подходит.
        if drone.land() is False:
            print("Clover2 не подтвердил запрос посадки")


if __name__ == "__main__":
    main()
