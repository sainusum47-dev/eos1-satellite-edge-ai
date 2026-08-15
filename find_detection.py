from ultralytics import YOLO
import os

print("Loading YOLO model...")

model = YOLO("yolo11n.pt")

root = r"data\EuroSAT\2750"

print("Scanning EuroSAT images...")
print("Dataset path:", root)

if not os.path.exists(root):
    print("ERROR: EuroSAT dataset folder was not found.")
    raise SystemExit

count = 0

for dp, ds, fs in os.walk(root):

    for f in fs:

        if not f.lower().endswith((".jpg", ".jpeg", ".png")):
            continue

        image_path = os.path.join(dp, f)

        count += 1

        print(f"Checking image {count}: {image_path}")

        results = model(image_path, verbose=False)

        boxes = results[0].boxes

        if boxes is not None and len(boxes) > 0:

            print()
            print("=" * 50)
            print("DETECTION FOUND!")
            print("=" * 50)

            print("IMAGE:")
            print(image_path)

            print("NUMBER OF DETECTIONS:")
            print(len(boxes))

            classes = []

            for cls in boxes.cls:
                class_id = int(cls)
                class_name = model.names[class_id]
                classes.append(class_name)

            print("CLASSES:")
            print(classes)

            print("=" * 50)

            raise SystemExit

print()
print("No YOLO detection was found.")