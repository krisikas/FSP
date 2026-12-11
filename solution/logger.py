import json
import cv2

log = {
    "racks": [],
    "objects": []
}

def addRack(id, file_name):
    log["racks"].append({
        "id": id,
        "image": file_name
    })

cnt_obj = 0
def addObject(rack_id, shelf, name, img):
    global cnt_obj
    cv2.imwrite(f"report/object_{cnt_obj}.jpg", img)
    log["objects"].append({
        "rack": rack_id,
        "shelf": shelf,
        "name": name,
        "image": f"report/object_{cnt_obj}.jpg"
    })
    cnt_obj += 1

def addFlightTime(time):
    log["flight_time_s"] = time

def saveLog():
    with open("report/report.json", "w") as f:
        f.write(json.dumps(log))
