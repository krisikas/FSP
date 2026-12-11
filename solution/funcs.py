from clover2 import Clover2
import cv2
import time
import math
import funcs
import consts as c
import logger
import vision

NAN = float("nan")


class Mission:
    def __init__(self):
        self.drone = Clover2("FSP_drone")
        self.detector = cv2.QRCodeDetector()
        self.speed = c.speed
        self.shelfs_z = c.shelfs_z
        self.racks_poses = c.racks_poses
        self.racks_shelfs_poses = c.racks_shelfs_poses
        time.sleep(1)

    def getImg(self, camera_name="front_camera"):
        return self.drone.camera(camera_name).get_image()

    def nav(self, frame = "map", x = NAN, y = NAN, z = NAN, yaw = NAN, speed = c.speed):
        self.drone.navigate_wait(frame_id=frame, x=x, y=y, z=z, speed=speed, yaw=yaw)

    def upDrone(self):
        print("Takeoff")
        self.nav(frame = "base_link", z=1.5)
        self.nav(x=0.0, y=0.0, z=1.5)

    def goRack(self, id):
        print(f"Go to rack {id}")
        # self.nav(yaw=self.racks_poses[id][2])

        self.nav(x=self.racks_poses[id][0], y=self.racks_poses[id][1], z=2.2, yaw=self.racks_poses[id][2])
        time.sleep(0.8)
        print(f"Save report rack{id}")
        cv2.imwrite(f"report/rack{id+1}.png", self.getImg())
        logger.addRack(id+1, f"report/rack{id+1}.jpg")

        for i in range(3):
            self.nav(x=self.racks_shelfs_poses[id][0], y=self.racks_shelfs_poses[id][1], z=self.shelfs_z[i], yaw=self.racks_shelfs_poses[id][2])
            time.sleep(0.5)




            print(f"Rack {id}, plate {i}")
            img = self.getImg()
            cv2.imwrite(f"img/{id}/plate{i}_raw.png", img)
            vision.proccess(id, i, img, logger)

    def start(self):
        start_time = time.time()
        print("Start mission")
        self.upDrone()

        self.goRack(0)
        self.goRack(3)
        self.goRack(2)
        self.goRack(1)

        print("End mission")
        self.nav(x=0.0, y=0.0, z=1.5)
        print("Land")
        self.drone.land()
        logger.addFlightTime(int(time.time()-start_time))
        logger.saveLog()
