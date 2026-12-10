#!/bin/bash
# Исторический запуск диагностической обёртки в ROS-окружении.
exec >/tmp/codex_c_mission.log 2>&1
set -e
source /opt/ros/jazzy/setup.bash
source /home/pi/clover2-dev/install/setup.bash
cd /home/pi/clover2-dev/contest_c
cp /tmp/codex_mission_c.py mission_c.py
python3 -u /tmp/codex_c_runner.py
