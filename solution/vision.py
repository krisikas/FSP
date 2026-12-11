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







from pathlib import Path

import cv2
import numpy as np
import consts as c


qcd = cv2.QRCodeDetector()
klever = cv2.imread(str(Path(__file__).with_name("klever_template.png")), cv2.IMREAD_GRAYSCALE)


def isQR(pts):
    if not np.isfinite(pts).all() or abs(cv2.contourArea(pts)) < 4:
        return False
    d = np.linalg.norm(pts - np.roll(pts, 1, axis=0), axis=1)
    w, h = d[0] + d[2], d[1] + d[3]
    return min(w, h) > 0 and max(w, h) <= 1.65 * min(w, h)


def readQR(frame, gray):
    data, pts, _ = qcd.detectAndDecode(gray)
    if data:
        return True, data

    _, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    ok, texts, multi, _ = qcd.detectAndDecodeMulti(bw)
    if ok:
        for text in texts:
            if text:
                return True, text

    found = False
    square = np.float32([[0, 0], [191, 0], [191, 191], [0, 191]])
    for group in (pts, multi):
        if group is None:
            continue
        for p in group.reshape(-1, 4, 2):
            p = p.astype(np.float32)
            if not isQR(p):
                continue
            found = True

            m = cv2.getPerspectiveTransform(p, square)
            qr = cv2.warpPerspective(gray, m, (192, 192))
            qr = cv2.copyMakeBorder(qr, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
            data, _, _ = qcd.detectAndDecode(qr)
            if data:
                return True, data

    big = cv2.resize(frame, None, fx=2, fy=2)
    data, pts, _ = qcd.detectAndDecode(big)
    if data:
        return True, data
    if pts is not None and isQR(pts.reshape(4, 2)):
        found = True
    return found, ""


def checkKlever(gray, limit):
    edge = cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), 35, 95)
    for scale in (0.50, 0.60, 0.70, 0.80, 0.90, 0.95, 1, 1.05, 1.10, 1.20):
        tmpl = cv2.resize(klever, None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
        if tmpl.shape[0] <= edge.shape[0] and tmpl.shape[1] <= edge.shape[1]:
            score = cv2.matchTemplate(edge, tmpl, cv2.TM_CCORR_NORMED).max()
            if score >= limit:
                return True
    return False


# names = ("klever_left.png", "klever_template.png", "klever_right.png")
# klever_imgs = [cv2.imread(str(Path(__file__).with_name(name)), cv2.IMREAD_GRAYSCALE)
#                for name in names if Path(__file__).with_name(name).is_file()]
#
# def checkKlever(gray, limit):
#     edge = cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), 35, 95)
#     for src in klever_imgs:
#         if src is None:
#             continue
#         for scale in (0.50, 0.60, 0.70, 0.80, 0.90, 0.95, 1, 1.05, 1.10, 1.20):
#             tmpl = cv2.resize(src, None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
#             if tmpl.shape[0] <= edge.shape[0] and tmpl.shape[1] <= edge.shape[1]:
#                 score = cv2.matchTemplate(edge, tmpl, cv2.TM_CCORR_NORMED).max()
#                 if score >= limit:
#                     return True
#     return False


def checkWhat(frame):

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    qr, data = readQR(frame, gray)
    if qr:
        if not data and checkKlever(gray, 0.65):
            return False, "klever_5"
        return True, data or "none"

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



    if checkKlever(gray, 0.34):
        return False, "klever_5"

    return False, "none"



def getShelfY(img):
    h, w = img.shape[:2]
    sy = h / 480
    dy = int(350 * sy)
    if h - dy < 3 or w < 8:
        return int(290 * sy), h

    hsv = cv2.cvtColor(img[dy:], cv2.COLOR_BGR2HSV)
    wood = cv2.inRange(hsv, (8, 42, 45), (34, 220, 255)) > 0
    dx = w // 8
    rows = (wood.mean(axis=1) > 0.72) & (
        wood[:, :dx].mean(axis=1) > 0.60
    ) & (wood[:, -dx:].mean(axis=1) > 0.60)
    ys = np.flatnonzero(rows[:-2] & rows[1:-1] & rows[2:])
    if len(ys) == 0:
        return int(290 * sy), h

    y = dy + int(ys[-1]) + 2
    return max(0, y - round(185 * sy)), min(h, y + round(8 * sy))


def cropShelf(img):
    h, w = img.shape[:2]
    sx, sy = w / 640, h / 480
    y1, y2 = int(290 * sy), h

    crop = img[y1:y2, int(120 * sx):int(520 * sx)]
    hsv = cv2.cvtColor(img[int(130 * sy):int(460 * sy)], cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (0, 0, 8), (179, 105, 105))
    kernel = np.ones((max(1, round(25 * sy)), 1), dtype=np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    cols = np.count_nonzero(mask, axis=0)

    xs = []
    for left, right in ((14, 175), (465, 626)):
        left, right = int(left * sx), int(right * sx)
        if right <= left:
            return crop
        x = left + np.argmax(cols[left:right])
        if cols[x] < 80 * sy:
            return crop
        dx = max(1, round(14 * sx))
        lo, hi = max(left, x - dx), min(right, x + dx + 1)
        near = np.flatnonzero(cols[lo:hi] >= 0.75 * cols[x]) + lo
        xs.append(int(np.median(near)))

    x1, x2 = xs
    width = x2 - x1
    if not 360 * sx <= width <= 540 * sx:
        return crop
    dx = round(width * 0.06)
    img = img[:, x1+dx:x2-dx]
    y1, y2 = getShelfY(img)
    return img[y1:y2, :]


def proccess(rack, shelf, img, logger):
    img = cropShelf(img)
    crop_place = img.shape[1] // 3
    
    cv2.imwrite(f"img/{rack}/plate{shelf}.png", img)
    
    obj_1 = checkWhat(img[:,:crop_place])
    obj_2 = checkWhat(img[:,crop_place:(crop_place*2)])
    obj_3 = checkWhat(img[:,(crop_place*2):])

    if(obj_1[1] != "none"):
        logger.addObject(rack+1, shelf+1, obj_1[1], img[:,:crop_place])
        print(f"Detected on rack_{rack}, shelf_{shelf}: {obj_1[1]}")
    if(obj_2[1] != "none"):
        logger.addObject(rack+1, shelf+1, obj_2[1], img[:,crop_place:(crop_place*2)])
        print(f"Detected on rack_{rack}, shelf_{shelf}: {obj_2[1]}")
    if(obj_3[1] != "none"):
        logger.addObject(rack+1, shelf+1, obj_3[1], img[:,(crop_place*2):])
        print(f"Detected on rack_{rack}, shelf_{shelf}: {obj_3[1]}")
