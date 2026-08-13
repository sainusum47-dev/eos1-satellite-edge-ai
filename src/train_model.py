from ultralytics import YOLO

model = YOLO("yolo11n.pt")

model.train(
    data="datasets/xView.v1i.yolov11/data.yaml",
    epochs=20,
    imgsz=320,
    batch=16,
    workers=4,
    cache=True,
    device="cpu",
    project="runs/detect",
    name="satellite_detector"
)