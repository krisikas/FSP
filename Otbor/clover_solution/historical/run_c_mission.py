# Диагностическая обёртка реального запуска: сохраняет кадр и печатает достигнутые позиции; алгоритм не меняет.
import importlib.util
import json
from pathlib import Path
import sys
import time
import cv2

folder=Path('/home/pi/clover2-dev/contest_c')
config=json.loads((folder/'mission_config.json').read_text())
spec=importlib.util.spec_from_file_location('mission_c','/tmp/codex_mission_c.py')
mission=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mission)
original=mission.find_color
previous=[None]

def find_color(image):
    result=original(image)
    cv2.imwrite(str(folder/'recognition_latest.png'),image)
    if result!=previous[0]:
        print('Camera detector:',result,flush=True)
        previous[0]=result
    return result

mission.find_color=find_color
fly=mission.fly
def tracked_fly(drone,frame,**coordinates):
    fly(drone,frame,**coordinates)
    for reference in ('map','odom'):
        try:
            print('Actual position',reference,drone.get_position(reference),flush=True)
        except Exception:
            pass
mission.fly=tracked_fly
x,y=config['map_marker']
sys.argv=['mission_c.py','--marker-x',str(x),'--marker-y',str(y)]
print('MISSION_BEGIN',config,flush=True)
mission.main()
print('MISSION_COMPLETE',flush=True)
