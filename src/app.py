import os
import time

from ultralytics import YOLO

from edge.classifier import classify_scene
from edge.priority_engine import calculate_priority
from edge.decision_engine import should_transmit
from edge.compressor import compress_image

from transmission.downlink import transmit_image
from ground_station.mission_log import log_mission


# =====================================================
# EOS-1 EARTH OBSERVATION SATELLITE SIMULATOR
# =====================================================

print("\n=====================================")
print(" EOS-1 EARTH OBSERVATION SATELLITE")
print(" ONBOARD EDGE AI SIMULATOR")
print("=====================================\n")


# =====================================================
# PROJECT PATHS
# =====================================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

IMAGE_PATH = os.path.join(
    PROJECT_ROOT,
    "data",
    "EuroSAT",
    "2750",
    "AnnualCrop",
    "AnnualCrop_1005.jpg"
)

YOLO_MODEL_PATH = os.path.join(
    PROJECT_ROOT,
    "yolo11n.pt"
)


# =====================================================
# CHECK INPUT IMAGE
# =====================================================

if not os.path.exists(IMAGE_PATH):

    print("ERROR: Satellite image not found.")

    print(f"\nExpected image:")
    print(IMAGE_PATH)

    raise FileNotFoundError(
        IMAGE_PATH
    )


print("[SYSTEM] Satellite image selected:")
print(IMAGE_PATH)
print()


# =====================================================
# START TIMER
# =====================================================

start_time = time.time()


# =====================================================
# STEP 1 : SCENE CLASSIFICATION
# =====================================================

print("[1] CLASSIFYING SATELLITE SCENE")
print("-------------------------------------")

try:

    scene, scene_confidence = classify_scene(
        IMAGE_PATH
    )

    print(
        f"Scene      : {scene}"
    )

    print(
        f"Confidence : "
        f"{scene_confidence * 100:.2f}%"
    )

except Exception as e:

    print(
        f"Classification error: {e}"
    )

    scene = "Unknown"
    scene_confidence = 0.0


print()


# =====================================================
# STEP 2 : ONBOARD AI OBJECT DETECTION
# =====================================================

print("[2] RUNNING ONBOARD AI DETECTION")
print("-------------------------------------")

try:

    if not os.path.exists(
        YOLO_MODEL_PATH
    ):

        raise FileNotFoundError(
            f"YOLO model not found: "
            f"{YOLO_MODEL_PATH}"
        )

    print(
        "Loading YOLO11 model..."
    )

    model = YOLO(
        YOLO_MODEL_PATH
    )

    results = model.predict(
        source=IMAGE_PATH,
        save=True,
        imgsz=320,
        conf=0.20,
        verbose=False
    )

    detections = []

    for result in results:

        if result.boxes is None:
            continue

        for box in result.boxes:

            cls = int(
                box.cls[0]
            )

            name = model.names[cls]

            confidence = float(
                box.conf[0]
            )

            detections.append(
                {
                    "class": name,
                    "confidence": round(
                        confidence * 100,
                        2
                    )
                }
            )


    if len(detections) == 0:

        print(
            "No objects detected."
        )

    else:

        print(
            f"Objects detected: "
            f"{len(detections)}"
        )

        for obj in detections:

            print(
                f" - {obj['class']} "
                f"({obj['confidence']:.2f}%)"
            )

except Exception as e:

    print(
        f"YOLO detection error: {e}"
    )

    detections = []


print()


# =====================================================
# STEP 3 : MISSION PRIORITY
# =====================================================

print("[3] CALCULATING MISSION PRIORITY")
print("-------------------------------------")

try:

    priority, score = calculate_priority(
        scene,
        detections
    )

except Exception as e:

    print(
        f"Priority calculation error: {e}"
    )

    priority = "LOW"
    score = 10


print(
    f"Priority Level : {priority}"
)

print(
    f"Priority Score : {score}"
)

print()


# =====================================================
# STEP 4 : TRANSMISSION DECISION
# =====================================================

print("[4] MAKING TRANSMISSION DECISION")
print("-------------------------------------")


decision = "DISCARD IMAGE"

transmission_status = (
    "NOT TRANSMITTED"
)

compressed_size = 0.0

original_size = (
    os.path.getsize(
        IMAGE_PATH
    ) / 1024.0
)


# =====================================================
# HIGH PRIORITY
# =====================================================

if priority == "HIGH":

    print(
        "HIGH priority detected."
    )

    print(
        "Decision : TRANSMIT IMAGE"
    )

    decision = "TRANSMIT IMAGE"


# =====================================================
# MEDIUM PRIORITY
# =====================================================

elif priority == "MEDIUM":

    try:

        transmit_required = (
            should_transmit(
                detections
            )
        )

    except Exception:

        transmit_required = (
            len(detections) > 0
        )


    if transmit_required:

        print(
            "Important object detected."
        )

        print(
            "Decision : TRANSMIT IMAGE"
        )

        decision = "TRANSMIT IMAGE"

    else:

        print(
            "Decision : DISCARD IMAGE"
        )

        print(
            "Reason   : "
            "Medium priority without "
            "important objects."
        )


# =====================================================
# LOW PRIORITY
# =====================================================

else:

    print(
        "Decision : DISCARD IMAGE"
    )

    print(
        "Reason   : Low priority scene."
    )


print()


# =====================================================
# STEP 5 : IMAGE COMPRESSION + DOWNLINK
# =====================================================

print("[5] ADAPTIVE COMPRESSION & DOWNLINK")
print("-------------------------------------")


if decision == "TRANSMIT IMAGE":

    try:

        compressed_path = (
            compress_image(
                IMAGE_PATH
            )
        )


        if compressed_path:

            compressed_size = (
                os.path.getsize(
                    compressed_path
                ) / 1024.0
            )

            print(
                "Image compressed successfully."
            )

            print(
                f"Original size   : "
                f"{original_size:.2f} KB"
            )

            print(
                f"Compressed size : "
                f"{compressed_size:.2f} KB"
            )


            transmission_success = (
                transmit_image(
                    compressed_path
                )
            )


            if transmission_success:

                transmission_status = (
                    "SUCCESS"
                )

                print(
                    "Transmission : SUCCESS"
                )

            else:

                transmission_status = (
                    "FAILED"
                )

                print(
                    "Transmission : FAILED"
                )


        else:

            transmission_status = (
                "COMPRESSION FAILED"
            )

            print(
                "Compression failed."
            )


    except Exception as e:

        transmission_status = (
            "FAILED"
        )

        print(
            f"Downlink error: {e}"
        )


else:

    print(
        "Image discarded onboard."
    )

    print(
        "No downlink required."
    )


print()


# =====================================================
# DATA REDUCTION
# =====================================================

if original_size > 0:

    data_reduction = (
        (
            original_size -
            compressed_size
        )
        / original_size
    ) * 100.0

else:

    data_reduction = 0.0


if data_reduction < 0:

    data_reduction = 0.0


# =====================================================
# PROCESSING LATENCY
# =====================================================

latency_ms = (
    time.time() -
    start_time
) * 1000.0


# =====================================================
# STEP 6 : MISSION LOG
# =====================================================

print("[6] RECORDING MISSION LOG")
print("-------------------------------------")


mission_data = {

    "satellite":
        "EOS-1",

    "mission":
        "Autonomous Earth Observation",

    "timestamp":
        time.strftime(
            "%Y-%m-%d %H:%M:%S UTC",
            time.gmtime()
        ),

    "selected_frame":
        os.path.basename(
            IMAGE_PATH
        ),

    "scene":
        scene,

    "scene_confidence":
        round(
            scene_confidence * 100,
            2
        ),

    "detections":
        detections,

    "priority":
        priority,

    "priority_score":
        score,

    "decision":
        decision,

    "original_size_kb":
        round(
            original_size,
            2
        ),

    "compressed_size_kb":
        round(
            compressed_size,
            2
        ),

    "data_reduction_percent":
        round(
            data_reduction,
            2
        ),

    "transmission_status":
        transmission_status,

    "latency_ms":
        round(
            latency_ms,
            2
        )
}


try:

    log_mission(
        mission_data
    )

    print(
        "Mission log updated successfully."
    )

except Exception as e:

    print(
        f"Mission logging error: {e}"
    )


# =====================================================
# MISSION SUMMARY
# =====================================================

print()
print("=====================================")
print("        EOS-1 MISSION SUMMARY")
print("=====================================")

print(
    f"Frame       : "
    f"{os.path.basename(IMAGE_PATH)}"
)

print(
    f"Scene       : "
    f"{scene}"
)

print(
    f"Priority    : "
    f"{priority}"
)

print(
    f"Decision    : "
    f"{decision}"
)

print(
    f"Original    : "
    f"{original_size:.2f} KB"
)

print(
    f"Compressed  : "
    f"{compressed_size:.2f} KB"
)

print(
    f"Reduction   : "
    f"{data_reduction:.2f}%"
)

print(
    f"Transmission: "
    f"{transmission_status}"
)

print(
    f"Latency     : "
    f"{latency_ms:.2f} ms"
)

print("=====================================")
print("      MISSION COMPLETED")
print("=====================================\n")