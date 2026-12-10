#!/bin/bash
# Исторический запуск: резервная копия мира, генерация метки seed 42, запуск Gazebo через Ogre1.
exec >/tmp/codex_c_sim.log 2>&1
set -e
export HOME=/home/pi
export DISPLAY=:0
export XAUTHORITY=/home/pi/.Xauthority
export XDG_RUNTIME_DIR=/run/user/1000
export DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus
export CLOVER2_GZ_SIM_RENDER_ENGINE=ogre
source /opt/ros/jazzy/setup.bash
source /home/pi/clover2-dev/install/setup.bash
mkdir -p /home/pi/clover2-dev/contest_c
cd /home/pi/clover2-dev/contest_c
python3 - <<'PY'
import importlib.util
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from ament_index_python.packages import get_package_share_directory
path=Path(get_package_share_directory('clover2_gz_sim'))/'worlds/clover2_aruco.sdf'
backup=Path('clover2_aruco.original.sdf')
if not backup.exists():
    backup.write_bytes(path.read_bytes())
spec=importlib.util.spec_from_file_location('generator','/tmp/codex_solution_b.py')
generator=importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)
output=generator.generate(backup.read_bytes(),42)
root=ET.fromstring(output)
assert root.find('world').get('name')=='clover2_aruco'
marker=root.find("world/model[@name='colored_marker']")
x,y,z,*_=map(float,marker.findtext('pose').split())
config={'world_marker':[x,y,z],'map_marker':[-x,-y], 'seed':42}
Path('mission_config.json').write_text(json.dumps(config,indent=2))
path.write_bytes(output)
print('Prepared contest world:',config,flush=True)
PY
exec ros2 launch clover2_sim gz_simple.launch.py
