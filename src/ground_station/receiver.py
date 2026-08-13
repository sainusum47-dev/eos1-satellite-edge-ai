import os
import shutil

SOURCE_FOLDER = "../runs/detect/predict-6"
DESTINATION_FOLDER = "received_images"


def receive_image():

    print("Receiver started...")

    print("Looking at:", os.path.abspath(SOURCE_FOLDER))

    if not os.path.exists(SOURCE_FOLDER):
        print("No transmitted image found.")
        return

    os.makedirs(DESTINATION_FOLDER, exist_ok=True)

    images = [
        f for f in os.listdir(SOURCE_FOLDER)
        if f.lower().endswith((".jpg", ".png"))
    ]

    print("Images found:", images)

    if len(images) == 0:
        print("No image received.")
        return

    latest = images[-1]

    src = os.path.join(SOURCE_FOLDER, latest)
    dst = os.path.join(DESTINATION_FOLDER, latest)

    shutil.copy(src, dst)

    print("Image received successfully!")
    print("Saved to:", dst)


if __name__ == "__main__":
    receive_image()