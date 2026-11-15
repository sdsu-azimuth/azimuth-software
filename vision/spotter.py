from ultralytics import YOLO
from pathlib import Path
import random
import datetime
import time

current_dir = Path(__file__).parent
photo_dir = current_dir.joinpath("test_photos")
model = YOLO("yolo26n.pt")  # load a pretrained YOLO26n model

photos = [f for f in photo_dir.iterdir() if f.is_file()]
num_processed = 600

results = model(photos[0]) # run inference on the first image to warm up the model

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