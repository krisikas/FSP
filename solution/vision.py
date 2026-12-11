# import cv2
# import numpy as np


# img = cv2.imread("img/3/plate0.png")
# img = img[380:,180:460]
# im = img[370:460,180:460]
# cv2.imwrite("vis.png", img[380:470,180:460])
# cv2.imwrite("vis.png", img[:,:93])
# cv2.imwrite("vis.png", img[:,93:187])
# cv2.imwrite("vis.png", img[:,187:])
# print(np.shape(img))





# import cv2
# import numpy as np

# def nothing(x):
#     pass

# cv2.namedWindow("HSV Controls")

# cv2.createTrackbar("H Min", "HSV Controls", 34, 179, nothing) rpi
# cv2.createTrackbar("H Max", "HSV Controls", 77, 179, nothing)
# cv2.createTrackbar("S Min", "HSV Controls", 7, 255, nothing)
# cv2.createTrackbar("S Max", "HSV Controls", 191, 255, nothing)
# cv2.createTrackbar("V Min", "HSV Controls", 100, 255, nothing)
# cv2.createTrackbar("V Max", "HSV Controls", 203, 255, nothing)
# cv2.createTrackbar("H Min", "HSV Controls", 75, 179, nothing) mag
# cv2.createTrackbar("H Max", "HSV Controls", 120, 179, nothing)
# cv2.createTrackbar("S Min", "HSV Controls", 122, 255, nothing)
# cv2.createTrackbar("S Max", "HSV Controls", 190, 255, nothing)
# cv2.createTrackbar("V Min", "HSV Controls", 94, 255, nothing)
# cv2.createTrackbar("V Max", "HSV Controls", 194, 255, nothing)
# cv2.createTrackbar("H Min", "HSV Controls", 8, 179, nothing) ball
# cv2.createTrackbar("H Max", "HSV Controls", 15, 179, nothing)
# cv2.createTrackbar("S Min", "HSV Controls", 185, 255, nothing)
# cv2.createTrackbar("S Max", "HSV Controls", 242, 255, nothing)
# cv2.createTrackbar("V Min", "HSV Controls", 135, 255, nothing)
# cv2.createTrackbar("V Max", "HSV Controls", 255, 255, nothing)
# cv2.createTrackbar("H Min", "HSV Controls", 19, 179, nothing) duck
# cv2.createTrackbar("H Max", "HSV Controls", 34, 179, nothing)
# cv2.createTrackbar("S Min", "HSV Controls", 174, 255, nothing)
# cv2.createTrackbar("S Max", "HSV Controls", 245, 255, nothing)
# cv2.createTrackbar("V Min", "HSV Controls", 140, 255, nothing)
# cv2.createTrackbar("V Max", "HSV Controls", 234, 255, nothing)
# cv2.createTrackbar("H Min", "HSV Controls", 0, 179, nothing) kettle
# cv2.createTrackbar("H Max", "HSV Controls", 11, 179, nothing)
# cv2.createTrackbar("S Min", "HSV Controls", 153, 255, nothing)
# cv2.createTrackbar("S Max", "HSV Controls", 203, 255, nothing)
# cv2.createTrackbar("V Min", "HSV Controls", 124, 255, nothing)
# cv2.createTrackbar("V Max", "HSV Controls", 235, 255, nothing)
# cv2.createTrackbar("H Min", "HSV Controls", 17, 179, nothing) bottle
# cv2.createTrackbar("H Max", "HSV Controls", 90, 179, nothing)
# cv2.createTrackbar("S Min", "HSV Controls", 12, 255, nothing)
# cv2.createTrackbar("S Max", "HSV Controls", 31, 255, nothing)
# cv2.createTrackbar("V Min", "HSV Controls", 140, 255, nothing)
# cv2.createTrackbar("V Max", "HSV Controls", 231, 255, nothing)

# while True:
#     img = cv2.imread("img/2/plate2.png")
#     frame = img[380:,180:460]

#     hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

#     h_min = cv2.getTrackbarPos("H Min", "HSV Controls")
#     h_max = cv2.getTrackbarPos("H Max", "HSV Controls")
#     s_min = cv2.getTrackbarPos("S Min", "HSV Controls")
#     s_max = cv2.getTrackbarPos("S Max", "HSV Controls")
#     v_min = cv2.getTrackbarPos("V Min", "HSV Controls")
#     v_max = cv2.getTrackbarPos("V Max", "HSV Controls", )

#     lower = np.array([h_min, s_min, v_min], dtype=np.uint8)
#     upper = np.array([h_max, s_max, v_max], dtype=np.uint8)

#     mask = cv2.inRange(hsv, lower, upper)
#     result = cv2.bitwise_and(frame, frame, mask=mask)

#     cv2.imshow("Original", frame)
#     cv2.imshow("Mask", mask)
#     cv2.imshow("Filtered", result)

#     key = cv2.waitKey(1) & 0xFF
#     if key == ord("p"):
#         print(f"lower = np.array([{h_min}, {s_min}, {v_min}])")
#         print(f"upper = np.array([{h_max}, {s_max}, {v_max}])")
#     elif key == ord("q") or key == 27:
#         break

# cap.release()
# cv2.destroyAllWindows()


    # while True:
    #     hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    #     mask = cv2.inRange(hsv, c.rpi_hsv[0], c.rpi_hsv[1])
    #     result = cv2.bitwise_and(frame, frame, mask=mask)
    #     cv2.imshow("Rpi", result)

    #     mask = cv2.inRange(hsv, c.yellow_duck_hsv[0], c.yellow_duck_hsv[1])
    #     result = cv2.bitwise_and(frame, frame, mask=mask)
    #     cv2.imshow("Duck", result)

    #     mask = cv2.inRange(hsv, c.milk_bottle_hsv[0], c.milk_bottle_hsv[1])
    #     result = cv2.bitwise_and(frame, frame, mask=mask)
    #     cv2.imshow("milk", result)

    #     mask = cv2.inRange(hsv, c.basketball_hsv[0], c.basketball_hsv[1])
    #     result = cv2.bitwise_and(frame, frame, mask=mask)
    #     cv2.imshow("ball", result)

    #     mask = cv2.inRange(hsv, c.kettle_hsv[0], c.kettle_hsv[1])
    #     result = cv2.bitwise_and(frame, frame, mask=mask)
    #     cv2.imshow("kettle", result)
        
    #     mask = cv2.inRange(hsv, c.mug_hsv[0], c.mug_hsv[1])
    #     result = cv2.bitwise_and(frame, frame, mask=mask)
    #     cv2.imshow("mug", result)

    #     key = cv2.waitKey(1) & 0xFF
    #     if key == ord("q") or key == 27:
    #         break







import cv2
import numpy as np
import consts as c


qcd = cv2.QRCodeDetector()


def checkWhat(frame):

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    data, points, _ = qcd.detectAndDecode(gray)
    if data:
        return True, data

    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    retval, decoded_info, points, _ = qcd.detectAndDecodeMulti(thresh)

    valid_info = [info for info in decoded_info if info] if retval else []
    if len(valid_info) > 0:
        return True, valid_info[0]


    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    mask_rpi = cv2.inRange(hsv, c.rpi_hsv[0], c.rpi_hsv[1]) # 1872
    contours, _ = cv2.findContours(mask_rpi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        biggest_contour = max(contours, key=cv2.contourArea)
        max_area = cv2.contourArea(biggest_contour)
        if(max_area > 1000):
            return False, "raspberry_pi"


    mask_duck = cv2.inRange(hsv, c.yellow_duck_hsv[0], c.yellow_duck_hsv[1])#1232, 1533
    contours, _ = cv2.findContours(mask_duck, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        biggest_contour = max(contours, key=cv2.contourArea)
        max_area = cv2.contourArea(biggest_contour)
        if(max_area > 900):
            return False, "yellow_duck"

    mask_bottle = cv2.inRange(hsv, c.milk_bottle_hsv[0], c.milk_bottle_hsv[1]) #754
    contours, _ = cv2.findContours(mask_bottle, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        biggest_contour = max(contours, key=cv2.contourArea)
        max_area = cv2.contourArea(biggest_contour)
        if(max_area > 400):
            return False, "milk_bottle"

    mask_ball = cv2.inRange(hsv, c.basketball_hsv[0], c.basketball_hsv[1]) #1493
    contours, _ = cv2.findContours(mask_ball, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        biggest_contour = max(contours, key=cv2.contourArea)
        max_area = cv2.contourArea(biggest_contour)
        if(max_area > 900):
            return False, "basketball"

    mask_kettle = cv2.inRange(hsv, c.kettle_hsv[0], c.kettle_hsv[1]) #1510
    contours, _ = cv2.findContours(mask_kettle, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        biggest_contour = max(contours, key=cv2.contourArea)
        max_area = cv2.contourArea(biggest_contour)
        if(max_area > 1000):
            return False, "kettle"
    
    mask_mug = cv2.inRange(hsv, c.mug_hsv[0], c.mug_hsv[1]) #1090, 1139
    contours, _ = cv2.findContours(mask_mug, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        biggest_contour = max(contours, key=cv2.contourArea)
        max_area = cv2.contourArea(biggest_contour)
        if(max_area > 500):
            return False, "mug"
    return False, "none"



def proccess(rack, shelf, img, logger):
    # img = cv2.imread(f"img/{rack}/plate{shelf}.png")

    if(shelf == 0):
        img = img[310:,120:520]
    elif(shelf == 1):
        img = img[310:,120:520]
    else:
        img = img[310:,120:520]
    
    cv2.imwrite(f"img/{rack}/plate{shelf}.png", img)
    
    obj_1 = checkWhat(img[:,:c.crop_place])
    obj_2 = checkWhat(img[:,c.crop_place:(c.crop_place*2)])
    obj_3 = checkWhat(img[:,(c.crop_place*2):])

    if(obj_1[1] != "none"):
        logger.addObject(rack+1, shelf+1, obj_1[1], img[:,:(c.crop_place)])
        print(f"Detected on rack_{rack}, shelf_{shelf}: {obj_1[1]}")
    if(obj_2[1] != "none"):
        logger.addObject(rack+1, shelf+1, obj_2[1], img[:,(c.crop_place):(c.crop_place*2)])
        print(f"Detected on rack_{rack}, shelf_{shelf}: {obj_2[1]}")
    if(obj_3[1] != "none"):
        logger.addObject(rack+1, shelf+1, obj_3[1], img[:,(c.crop_place*2):])
        print(f"Detected on rack_{rack}, shelf_{shelf}: {obj_3[1]}")
