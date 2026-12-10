import ast
import importlib.util
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

import cv2
import numpy as np

path=Path(__file__).resolve().parent.parent/'src'/'mission_c.py'
ast.parse(path.read_text(),feature_version=(3,11))
spec=importlib.util.spec_from_file_location('mission_c',path)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
rng=np.random.default_rng(31)

for name,bgr in [('red',(0,0,255)),('yellow',(0,255,255)),('blue',(255,0,0))]:
    for brightness in (0.35,0.65,1.0):
        for radius in (7,15,35):
            image=np.full((480,640,3),175,np.uint8)
            cv2.circle(image,(340,230),radius,tuple(int(v*brightness) for v in bgr),-1)
            noise=rng.normal(0,3,image.shape)
            image=np.clip(image.astype(float)+noise,0,255).astype(np.uint8)
            image=cv2.GaussianBlur(image,(3,3),0)
            assert module.find_color(image)==name,(name,brightness,radius)

for background in (0,150,255):
    assert module.find_color(np.full((480,640,3),background,np.uint8)) is None
rectangle=np.full((480,640,3),180,np.uint8)
cv2.rectangle(rectangle,(270,230),(370,250),(0,0,255),-1)
assert module.find_color(rectangle) is None
square=np.full((480,640,3),180,np.uint8)
cv2.rectangle(square,(290,210),(350,270),(255,0,0),-1)
assert module.find_color(square) is None

with patch.object(module.time,'sleep'):
    image=np.full((480,640,3),150,np.uint8)
    cv2.circle(image,(320,240),20,(255,0,0),-1)
    count=[0]
    def read():
        count[0]+=1
        return count[0],image
    assert module.recognize(read)=='blue'
    assert count[0]==7
    stamps=iter([1,1,1,2,2,3,3,4,5,6,7])
    calls=[0]
    def read_repeated():
        calls[0]+=1
        return next(stamps),image
    assert module.recognize(read_repeated)=='blue'
    assert calls[0]==11

class Clock:
    now=0.0
    def monotonic(self):
        return self.now
    def sleep(self,seconds):
        self.now+=seconds

clock=Clock()
class LandingDrone:
    def land(self):
        return True
    def is_armed(self):
        return clock.now<1.0

with patch.object(module.time,'sleep',clock.sleep),patch.object(module.time,'monotonic',clock.monotonic):
    module.land_and_wait(LandingDrone())
assert 3<=clock.now<4

class Task:
    def __init__(self,events,fail=False):
        self.events=events
        self.fail=fail
    def wait(self,timeout):
        if self.fail:
            raise TimeoutError('test timeout')
        return True
    def cancel(self):
        self.events.append('cancel')

class Drone:
    def __init__(self,events,fail=False):
        self.events=events
        self.fail=fail
    def navigate(self,**kwargs):
        self.events.append(('fly',kwargs))
        return Task(self.events,self.fail)
    def is_armed(self):
        return True
    def get_position(self,frame):
        return SimpleNamespace(x=0,y=0,z=1)

class Recorder:
    def __init__(self,events,fail=False):
        self.events=events
        self.active=False
        self.fail=fail
    def start(self):
        self.events.append('start')
        if self.fail:
            raise RuntimeError('recording refused')
        self.active=True
    def stop(self):
        self.events.append('stop')
        self.active=False
        return '/test/recorder.zip'

for color,destination in module.DESTINATIONS.items():
    events=[]
    drone=Drone(events)
    recorder=Recorder(events)
    def publish(value):
        events.append(('publish',value))
    with patch.object(module.time,'sleep'),patch.object(module,'land_and_wait',side_effect=lambda d:events.append('landed')):
        module.mission(drone,recorder,lambda:color,publish,1.5,1.5,1.0)
    assert events[0]=='start'
    assert events[-2:]==['landed','stop']
    flights=[e[1] for e in events if isinstance(e,tuple) and e[0]=='fly']
    assert len(flights)==3
    assert flights[0]['frame_id']=='base_link'
    assert flights[1]['x']==flights[1]['y']==1.5
    assert (flights[2]['x'],flights[2]['y'])==destination
    assert events.index(('publish',color))<events.index(('fly',flights[2]))

events=[]
try:
    module.mission(Drone(events),Recorder(events,fail=True),lambda:'red',lambda c:None,1.5,1.5,1.0)
except RuntimeError:
    pass
else:
    raise AssertionError('Recording failure was ignored')
assert events==['start']

events=[]
with patch.object(module,'land_and_wait',side_effect=lambda d:events.append('landed')):
    try:
        module.mission(Drone(events,fail=True),Recorder(events),lambda:'red',lambda c:None,1.5,1.5,1.0)
    except TimeoutError:
        pass
    else:
        raise AssertionError('Navigation failure was ignored')
assert 'cancel' in events
assert events[-2:]==['landed','stop']

print('PASS: 27 noisy/blurred color images, blank frames, rectangle/square rejection')
print('PASS: recognition requires seven fresh frames and ignores repeated timestamps')
print('PASS: landing wait requires two continuous seconds disarmed')
print('PASS: all three routes and recording/color/landing order using mocks')
print('PASS: recording refusal prevents takeoff; navigation error cancels and finalizes')
print('Python 3.11 syntax checked; ROS 2 and Gazebo execution NOT tested')
