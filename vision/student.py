from ultralytics import YOLO
from PIL import Image
import time
from pathlib import Path
import cv2
import os

dir_path = os.path.dirname(__file__)

folder_path = Path(dir_path + "/test_photos/")
new_folders = Path(dir_path + "/processed/")

model = YOLO("yolo26s.pt")

start = time.time()
photo_num = 0
for picture in folder_path.iterdir():
    if picture.is_file() and ".gitkeep" not in picture.name:
        name_folder = Path(str(new_folders) + "/" + picture.name.split('.')[0])
        name_folder.mkdir(parents=True, exist_ok=True)

        photo_path = str(folder_path) + "/" + picture.name
        results = model(photo_path)
        result = results[0]

        num = 0
        for box in result.boxes:
            
            # Bounding box in ORIGINAL image coordinates
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)

            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            class_name = result.names[class_id]

            # Center, width, and height
            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2
            width = x2 - x1
            height = y2 - y1

            object_crop = result.orig_img[y1:y2, x1:x2]
            cv2.imwrite(str(name_folder) + "/crop" + str(num) + ".jpg", object_crop)

            print(f"Class: {class_name}")
            print(f"Confidence: {confidence:.3f}")
            print(f"Bounding box: ({x1}, {y1}) to ({x2}, {y2})")
            print(f"Center: ({center_x}, {center_y})")
            print(f"Size: {width} x {height}")
            num += 1

        # Draw the detection on the image
        annotated_image = result.plot(str(name_folder) + "/crop" + str(num) + ".jpg")

        # Save the annotated image
        cv2.imwrite(str(name_folder) + "/annotated" + str(photo_num) +".jpg", annotated_image)

        print("Saved annotated image as " + "annotated" + str(photo_num) +".jpg")
        photo_num += 1

end = time.time()

print(f"this took {round(end-start,3)} seconds to complete")