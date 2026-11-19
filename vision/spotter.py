from ultralytics import YOLO
from pathlib import Path
import random
import datetime
import time

current_dir = Path(__file__).parent
photo_dir = current_dir.joinpath("test_photos")
model = YOLO("yolo26s.pt")  # load a pretrained YOLO26n model

photos = [f for f in photo_dir.iterdir() if f.is_file()]
num_processed = 600

results = model(photos[0]) # run inference on the first image to warm up the model

def test():
    start_time = datetime.datetime.now()
    for i in range(num_processed):
        file = random.choice(photos)
        if ".gitkeep" in str(file):
                print("Skipping .gitkeep file")
        else:
            print(f"Running inference on {file}")
        

            results = model(file)  # run inference

            for result in results:
                for box, confidence, class_id in zip(result.boxes.xyxy, result.boxes.conf, result.boxes.cls):
                    print(f"Box: {box}, Confidence: {confidence}, Class ID: {class_id}")
                    
            # time.sleep(1/5)

    end_time = datetime.datetime.now()
    elapsed_time = (end_time - start_time).total_seconds()
    print(f"Total time taken for inference on {num_processed} images: {elapsed_time}")
    print(f"images processed per second: {num_processed / elapsed_time}")

def look(photoName):
    photo_path = photo_dir.joinpath(photoName)
    print(f"we recieved this file{photo_path}")

    boundingBoxes = []

    results = model(photo_path)
    result = results[0]

    for box in result.boxes:
        #we need class
        #we need confidence
        box = box.xyxy[0].cpu().numpy().astype(int)
        boundingBoxes.append(box)

    print(boundingBoxes)
    pass

look("photo11.jpeg")