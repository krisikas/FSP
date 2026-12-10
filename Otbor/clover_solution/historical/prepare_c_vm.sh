#!/bin/bash
# Исторический сценарий подготовки ветки и сборки; абсолютные пути относятся к использованной VM.
exec >/tmp/codex_c_prepare.log 2>&1
set -e
date -u
cd /home/pi/clover2-dev
source /opt/ros/jazzy/setup.bash
source install/setup.bash
git -C src/clover2-sim branch -a
git -C src/clover2-sim log -1 --oneline
git -C src/clover2-sim fetch --depth 1 origin move-map
git -C src/clover2-sim switch -C move-map FETCH_HEAD
git -C src/clover2-sim status --short --branch
readlink -f install/clover2_gz_sim/share/clover2_gz_sim/worlds/clover2_aruco.sdf
python3 - <<'PY'
import pathlib
import yaml
p=pathlib.Path('/etc/fsp-bag-recorder/recorder.yaml')
data=yaml.safe_load(p.read_text())
for name,node in data.items():
    if isinstance(node,dict):
        params=node.get('ros__parameters',{})
        print('Recorder parameter names:',list(params))
        for key,value in params.items():
            if key in ('topics','output_dir','output_directory','storage_id','use_sim_time'):
                print(key,value)
PY
colcon build --symlink-install --packages-select clover2_gz_sim clover2_sim --executor sequential
printf 'PREPARE_COMPLETE\n'
