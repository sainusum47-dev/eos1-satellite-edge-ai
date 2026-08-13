import os
import cv2
import numpy as np
import tensorflow as tf


# ============================================================
# EOS-1 EURO-SAT AI CLASSIFIER
# ============================================================

print("[EOS-1] Loading EuroSAT model...")


# ------------------------------------------------------------
# FIND PROJECT ROOT
# ------------------------------------------------------------

EDGE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

SRC_DIR = os.path.dirname(EDGE_DIR)

MODEL_PATH = os.path.join(
    SRC_DIR,
    "models",
    "eurosat_model.keras"
)


# ------------------------------------------------------------
# EURO-SAT CLASSES
# ------------------------------------------------------------

CLASSES = [
    "AnnualCrop",
    "Forest",
    "HerbaceousVegetation",
    "Highway",
    "Industrial",
    "Pasture",
    "PermanentCrop",
    "Residential",
    "River",
    "SeaLake"
]


# ------------------------------------------------------------
# LOAD MODEL
# ------------------------------------------------------------

model = None

try:

    if os.path.exists(MODEL_PATH):

        model = tf.keras.models.load_model(
            MODEL_PATH
        )

        print(
            f"[EOS-1] EuroSAT model loaded: "
            f"{MODEL_PATH}"
        )

    else:

        print(
            f"[EOS-1] ERROR: EuroSAT model not found:\n"
            f"{MODEL_PATH}"
        )

except Exception as error:

    print(
        f"[EOS-1] ERROR loading EuroSAT model: "
        f"{error}"
    )


# ============================================================
# CLASSIFICATION FUNCTION
# ============================================================

def classify_scene(image_path):

    # --------------------------------------------------------
    # CHECK MODEL
    # --------------------------------------------------------

    if model is None:

        print(
            "[EOS-1] EuroSAT classifier unavailable."
        )

        return "UNKNOWN", 0.0


    # --------------------------------------------------------
    # READ IMAGE
    # --------------------------------------------------------

    print(
        f"[EOS-1] Reading image: {image_path}"
    )

    image = cv2.imread(image_path)

    if image is None:

        print(
            "[EOS-1] ERROR: Unable to read image."
        )

        return "UNKNOWN", 0.0


    # --------------------------------------------------------
    # CONVERT BGR → RGB
    # --------------------------------------------------------

    image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )


    # --------------------------------------------------------
    # RESIZE TO EURO-SAT MODEL INPUT
    # --------------------------------------------------------

    image = cv2.resize(
        image,
        (64, 64)
    )


    # --------------------------------------------------------
    # NORMALIZE
    # --------------------------------------------------------

    image = image.astype(
        "float32"
    ) / 255.0


    # --------------------------------------------------------
    # ADD BATCH DIMENSION
    # --------------------------------------------------------

    image = np.expand_dims(
        image,
        axis=0
    )


    # --------------------------------------------------------
    # RUN AI
    # --------------------------------------------------------

    print(
        "[EOS-1] Running EuroSAT classification..."
    )

    prediction = model.predict(
        image,
        verbose=0
    )


    # --------------------------------------------------------
    # GET BEST CLASS
    # --------------------------------------------------------

    index = int(
        np.argmax(prediction[0])
    )

    scene = CLASSES[index]

    confidence = float(
        np.max(prediction[0])
    )


    # --------------------------------------------------------
    # RESULT
    # --------------------------------------------------------

    print(
        f"[EOS-1] EuroSAT result: "
        f"{scene} "
        f"({confidence * 100:.2f}%)"
    )


    return scene, confidence