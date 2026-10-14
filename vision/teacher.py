import os
import pathlib
import sys
import cv2
import numpy as np

import torch
from PIL import Image
from transformers import AutoProcessor, AutoModelForZeroShotObjectDetection

model_id = "IDEA-Research/grounding-dino-tiny"

processor = AutoProcessor.from_pretrained(model_id)
model = AutoModelForZeroShotObjectDetection.from_pretrained(model_id, device_map="auto")

image_dir = pathlib.Path(os.path.dirname(__file__) + "/test_photos")

# photo = next((x for x in image_dir.iterdir() if x.is_file()), None)
photo = pathlib.Path("/Users/duanegennaro/C-UASC/azimuth-software/vision/test_photos/photo9.jpeg")

if (photo):
    print(f"we got this {photo}")
else:
    print("it didn't work lil bro")
    sys.exit()

image = Image.open(photo).convert("RGB")

text_labels = [["white and black flag"]]

inputs = processor(images=image, text=text_labels, return_tensors="pt").to(model.device)
with torch.no_grad():
    outputs=model(**inputs)

results = processor.post_process_grounded_object_detection(
    outputs,
    inputs.input_ids,
    threshold=0.4,
    text_threshold=0.3,
    target_sizes=[image.size[::-1]]
)

result = results[0]
# Convert PIL RGB image to OpenCV BGR image
image_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

for box, score, label in zip(
    result["boxes"],
    result["scores"],
    result["labels"]
):
    # Convert coordinates to integers
    x1, y1, x2, y2 = map(int, box.tolist())
    confidence = float(score)

    # Draw bounding box
    cv2.rectangle(
        image_cv,
        (x1, y1),
        (x2, y2),
        (0, 255, 0),
        3
    )

    # Label text
    label_text = f"{label}: {confidence:.2f}"

    # Draw a filled background behind the text
    text_x = x1
    text_y = max(y1 - 10, 25)

    (text_width, text_height), baseline = cv2.getTextSize(
        label_text,
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        2
    )

    cv2.rectangle(
        image_cv,
        (text_x, text_y - text_height - baseline),
        (text_x + text_width, text_y + baseline),
        (0, 255, 0),
        -1
    )

    # Draw text in black
    cv2.putText(
        image_cv,
        label_text,
        (text_x, text_y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 0, 0),
        2
    )

    print(
        f"Detected {label} "
        f"with confidence {confidence:.3f} "
        f"at [{x1}, {y1}, {x2}, {y2}]"
    )

# Save the annotated image
output_path = photo.parent / f"{photo.stem}_detected.jpeg"
cv2.imwrite(str(output_path), image_cv)

print(f"Saved annotated image to: {output_path}")

