from clover2 import Clover2
import cv2
import time
import math
import funcs
import consts as c


if __name__ == "__main__":
    mis = funcs.Mission()

    mis.start()

# import cv2
# from clover2 import Clover2

# drone = Clover2()
# detector = cv2.QRCodeDetector()

# while True:
#     img = drone.camera("front_camera").get_image()
#     data, bbox, _ = detector.detectAndDecode(img)
#     if data:
#         print(f"QR Code: {data}")
#         break
