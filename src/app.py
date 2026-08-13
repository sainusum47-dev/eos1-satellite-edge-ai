import os
from ultralytics import YOLO

from edge.classifier import classify_scene
from edge.priority_engine import calculate_priority
from edge.decision_engine import should_transmit
from edge.compressor import compress_image

from transmission.downlink import transmit_image
from ground_station.mission_log import log_mission


print("\n=====================================")
print(" EARTH OBSERVATION SATELLITE SIMULATOR")
print("=====================================\n")


IMAGE_PATH = "../test.png"


# =====================================================
# STEP 1 : Scene Classification
# =====================================================

print("[1] Classifying Satellite Scene...\n")

scene, scene_confidence = classify_scene(IMAGE_PATH)

print(f"Scene      : {scene}")
print(f"Confidence : {scene_confidence * 100:.2f}%\n")


# =====================================================
# STEP 2 : Object Detection
# =====================================================

print("[2] Running Onboard AI Detection...\n")

model = YOLO(
    "../runs/detect/runs/detect/satellite_detector-2/weights/best.pt"
)

results = model.predict(
    source=IMAGE_PATH,
    save=True,
    imgsz=320,
    conf=0.25
)


detections = []


for result in results:

    for box in result.boxes:

        cls = int(box.cls[0])
        name = model.names[cls]
        confidence = float(box.conf[0])

        detections.append(
            {
                "class": name,
                "confidence": confidence
            }
        )


if len(detections) == 0:

    print("No important objects detected.\n")

else:

    print("Detected Objects:\n")

    for obj in detections:

        print(
            f" - {obj['class']} "
            f"({obj['confidence']:.2f})"
        )

    print()


# =====================================================
# STEP 3 : Priority Calculation
# =====================================================

print("[3] Calculating Mission Priority...\n")

priority, score = calculate_priority(
    scene,
    detections
)

print(f"Priority Level : {priority}")
print(f"Priority Score : {score}\n")


# =====================================================
# STEP 4 : Final Transmission Decision
# =====================================================

print("[4] Final Transmission Decision...\n")


# -----------------------------------------------------
# Default values for mission logging
# -----------------------------------------------------

decision = "DISCARD IMAGE"
transmission_status = "NOT ATTEMPTED"

original_size = os.path.getsize(IMAGE_PATH) / 1024

compressed_size = 0


# =====================================================
# HIGH PRIORITY
# =====================================================

if priority == "HIGH":

    print("Decision : TRANSMIT IMAGE\n")

    decision = "TRANSMIT IMAGE"

    compressed_path = compress_image(IMAGE_PATH)

    if compressed_path:

        print("\nImage compressed successfully.")

        compressed_size = (
            os.path.getsize(compressed_path) / 1024
        )

        transmission_success = transmit_image(
            compressed_path
        )

        if transmission_success:

            transmission_status = "SUCCESS"

            print("\nTransmission Successful!")

        else:

            transmission_status = "FAILED"

            print("\nTransmission Failed!")

    else:

        transmission_status = "COMPRESSION FAILED"

        print("\nCompression Failed!")


# =====================================================
# MEDIUM PRIORITY
# =====================================================

elif priority == "MEDIUM":

    if should_transmit(detections):

        print("Decision : TRANSMIT IMAGE\n")

        decision = "TRANSMIT IMAGE"

        compressed_path = compress_image(
            IMAGE_PATH
        )

        if compressed_path:

            print("\nImage compressed successfully.")

            compressed_size = (
                os.path.getsize(compressed_path) / 1024
            )

            transmission_success = transmit_image(
                compressed_path
            )

            if transmission_success:

                transmission_status = "SUCCESS"

                print("\nTransmission Successful!")

            else:

                transmission_status = "FAILED"

                print("\nTransmission Failed!")

        else:

            transmission_status = "COMPRESSION FAILED"

            print("\nCompression Failed!")

    else:

        decision = "DISCARD IMAGE"

        transmission_status = "NOT TRANSMITTED"

        print("Decision : DISCARD IMAGE")
        print("Reason   : Medium priority but no important objects.")


# =====================================================
# LOW PRIORITY
# =====================================================

else:

    decision = "DISCARD IMAGE"

    transmission_status = "NOT TRANSMITTED"

    print("Decision : DISCARD IMAGE")
    print("Reason   : Low priority scene.")


# =====================================================
# STEP 5 : Mission Logging
# =====================================================

print("\n[5] Recording Mission Log...\n")


log_mission(
    scene=scene,
    confidence=scene_confidence * 100,
    priority=priority,
    score=score,
    original_size=original_size,
    compressed_size=compressed_size,
    decision=decision,
    transmission_status=transmission_status
)


print("Mission log updated successfully.")


# =====================================================
# MISSION COMPLETE
# =====================================================

print("\n=====================================")
print(" Mission Completed Successfully ")
print("=====================================")