import os
import cv2

# Path to EuroSAT dataset
DATASET_PATH = "../data/EuroSAT/2750"

# Image size
IMG_SIZE = 64


def load_dataset():
    images = []
    labels = []

    classes = sorted(os.listdir(DATASET_PATH))

    print("Classes Found:")
    print(classes)
    print("-" * 50)

    for label, class_name in enumerate(classes):

        class_path = os.path.join(DATASET_PATH, class_name)

        if not os.path.isdir(class_path):
            continue

        print(f"Loading {class_name}...")

        for image_name in os.listdir(class_path):

            image_path = os.path.join(class_path, image_name)

            image = cv2.imread(image_path)

            if image is None:
                continue

            image = cv2.resize(image, (IMG_SIZE, IMG_SIZE))

            images.append(image)
            labels.append(label)

    print("-" * 50)
    print("Dataset Loaded Successfully!")
    print("Total Images :", len(images))
    print("Total Classes:", len(classes))

    return images, labels, classes


if __name__ == "__main__":

    images, labels, classes = load_dataset()

    print("\nExample Labels:")
    print(labels[:20])