from os import path
import cv2
from pathlib import Path
from datetime import datetime

pipeline = (
    "nvarguscamerasrc sensor-id=0 ! "
    "video/x-raw(memory:NVMM), width=(int)1920, height=(int)1080, "
    "format=(string)NV12, framerate=(fraction)30/1 ! "
    "nvvidconv flip-method=0 ! "
    "video/x-raw, format=(string)BGRx ! "
    "videoconvert ! video/x-raw, format=(string)BGR ! "
    "appsink"
)

camera = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)

if not camera.isOpened():
    print("Could not open camera")
    exit()

# Let the camera adjust exposure and focus
for _ in range(30):
    success, frame = camera.read()

if success:
    filename = f"photo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    photo_path = path(__file__).parent.joinpath("photos").joinpath(filename)
    # cv2.imwrite(filename, frame)
    print(f"Photo saved as {photo_path}")
else:
    print("Could not capture image")

camera.release()