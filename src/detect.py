from ultralytics import YOLO

# Load trained YOLO model only once
model = YOLO("../runs/detect/runs/detect/satellite_detector-2/weights/best.pt")


def detect_objects(image_path):
    """
    Detect objects in a satellite image.

    Returns:
        detections (list):
        [
            {"class": "Car", "confidence": 0.91},
            {"class": "Truck", "confidence": 0.84}
        ]
    """

    results = model.predict(
        source=image_path,
        save=True,
        imgsz=320,
        conf=0.25
    )

    detections = []

    for result in results:

        for box in result.boxes:

            class_id = int(box.cls[0])

            confidence = float(box.conf[0])

            class_name = model.names[class_id]

            detections.append({
                "class": class_name,
                "confidence": confidence
            })

    return detections


# Test this file directly
if __name__ == "__main__":

    detections = detect_objects("../test.png")

    print("\nDetected Objects")

    for obj in detections:
        print(obj)