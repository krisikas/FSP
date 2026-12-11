"""Offline UTM experiment. Run with python3 solution/experiments/utm_vision_probe.py."""

from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

import cv2


ROOT = Path(__file__).resolve().parents[1]

# Dev values from consts.py, with largest-contour thresholds:
# raspberry_pi (34, 7, 100)..(77, 191, 203), 1000
# yellow_duck  (19, 174, 140)..(34, 245, 234), 900
# milk_bottle  (17, 12, 140)..(90, 31, 231), 400
# basketball   (8, 185, 135)..(15, 242, 255), 900
# kettle       (0, 160, 124)..(11, 190, 235), 1000
# mug          (75, 122, 94)..(120, 190, 194), 500
UTM_MASKS = [
    ("raspberry_pi", (34, 7, 100), (77, 191, 203), 440),
    ("yellow_duck", (14, 182, 238), (25, 250, 255), 480),
    ("milk_bottle", (17, 12, 140), (90, 31, 231), 225),
    ("basketball", (8, 185, 135), (15, 242, 255), 900),
    ("kettle", (0, 160, 124), (11, 190, 235), 750),
    ("mug", (75, 122, 94), (120, 190, 194), 430),
]

# Manually calibrated on the four saved overview shots. The y coordinates run top to bottom.
WIDE_GRID = [
    (173, 436, (118, 196, 335, 480)),
    (229, 490, (124, 191, 324, 473)),
    (180, 445, (115, 199, 343, 480)),
    (226, 481, (111, 183, 319, 462)),
]
BOX_LABELS = {"inventory_box_duck": "Rubber Duck", "inventory_box_pi": "Raspberry Pi"}
DETECTOR = cv2.QRCodeDetector()


def expected_objects():
    world = ET.parse(ROOT / "clover2_gz_sim/worlds/clover2_aruco.sdf")
    objects = {}
    for entry in world.findall("world/include"):
        name = entry.findtext("name")
        if not name.startswith("alabuga_inventory_"):
            continue
        rack, shelf, slot = name.split("_")[-3:]
        model = entry.findtext("uri").split("/")[-1]
        objects[("CBAD".index(rack) + 1, 4 - int(shelf), int(slot))] = BOX_LABELS.get(model, model)
    return objects


def slots(wide):
    for rack in range(1, 5):
        if wide:
            image = cv2.imread(str(ROOT / f"report/rack{rack}.png"))
            left, right, edges = WIDE_GRID[rack - 1]
        for shelf in range(1, 4):
            if wide:
                top, bottom = edges[3 - shelf:5 - shelf]
                crop = image[top:bottom, left:right]
            else:
                path = ROOT / f"img/{rack - 1}/plate{shelf - 1}_raw.png"
                crop = cv2.imread(str(path))[310:, 120:520]
            width = crop.shape[1]
            for slot in range(1, 4):
                x0 = (slot - 1) * width // 3
                x1 = slot * width // 3
                yield (rack, shelf, slot), crop[:, x0:x1]


def edges(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), 35, 95)


def drone_score(frame, template):
    scene = edges(frame)
    scores = []
    for scale in (0.50, 0.60, 0.70, 0.80, 0.90, 0.95, 1, 1.05, 1.10, 1.20):
        scaled = cv2.resize(template, None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
        if all(a <= b for a, b in zip(scaled.shape, scene.shape)):
            scores.append(float(cv2.matchTemplate(scene, scaled, cv2.TM_CCORR_NORMED).max()))
    return max(scores, default=0.0)


def classify(frame, wide, score):
    for scale in (1, 2):
        qr_frame = cv2.resize(frame, None, fx=scale, fy=scale) if scale != 1 else frame
        qr, _, _ = DETECTOR.detectAndDecode(qr_frame)
        if qr in BOX_LABELS.values():
            return qr
    if score >= 0.34:
        return "klever_5"
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    for name, low, high, threshold in UTM_MASKS:
        mask = cv2.inRange(hsv, low, high)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        area = max(map(cv2.contourArea, contours), default=0)
        if area > threshold * (0.48 if wide else 1):
            return name
    return None


def main():
    backup = cv2.imread(str(ROOT / "img_backup/img/3/plate1_raw.png"))
    template = edges(backup[339:414, 279:369])
    truth = expected_objects()
    for wide in (False, True):
        total = Counter()
        scores = []
        print("\nOverview" if wide else "\nSeparate shelves")
        for key, frame in slots(wide):
            score = drone_score(frame, template)
            actual = classify(frame, wide, score)
            expected = truth.get(key)
            scores.append((score, key))
            if expected is not None:
                total["correct" if actual == expected else "missed" if actual is None else "wrong"] += 1
            elif actual is not None:
                total["false_positive"] += 1
            if expected != actual:
                print(f"{key}: {expected} -> {actual}")
        print(dict(total))
        print("Highest Clover 5 scores:", [(round(score, 3), key) for score, key in sorted(scores, reverse=True)[:4]])


if __name__ == "__main__":
    main()
