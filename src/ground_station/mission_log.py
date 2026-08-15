import os
import re


# =====================================================
# Configuration
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LOG_FILE = os.path.join(
    BASE_DIR,
    "mission_log.txt"
)


# =====================================================
# Log Mission
# =====================================================

def log_mission(mission_data):
    """
    Saves one completed EOS-1 mission to mission_log.txt.

    Accepts the dictionary returned by the satellite
    autonomous mission API.
    """

    os.makedirs(BASE_DIR, exist_ok=True)

    timestamp = mission_data.get(
        "timestamp",
        "N/A"
    )

    satellite = mission_data.get(
        "satellite",
        "EOS-1"
    )

    mission = mission_data.get(
        "mission",
        "Autonomous Earth Observation"
    )

    selected_frame = mission_data.get(
        "selected_frame",
        "N/A"
    )

    scene = mission_data.get(
        "scene",
        "Unknown"
    )

    scene_confidence = mission_data.get(
        "scene_confidence",
        0
    )

    detections = mission_data.get(
        "detections",
        []
    )

    priority = mission_data.get(
        "priority",
        "UNKNOWN"
    )

    priority_score = mission_data.get(
        "priority_score",
        0
    )

    decision = mission_data.get(
        "decision",
        "UNKNOWN"
    )

    original_size = mission_data.get(
        "original_size_kb",
        0
    )

    compressed_size = mission_data.get(
        "compressed_size_kb",
        0
    )

    data_reduction = mission_data.get(
        "data_reduction_percent",
        0
    )

    transmission_status = mission_data.get(
        "transmission_status",
        "UNKNOWN"
    )

    latency = mission_data.get(
        "latency_ms",
        0
    )


    # -------------------------------------------------
    # Convert detections to readable text
    # -------------------------------------------------

    if isinstance(detections, list):

        detection_names = []

        for detection in detections:

            if isinstance(detection, dict):

                name = detection.get(
                    "class",
                    "Unknown"
                )

                confidence = detection.get(
                    "confidence",
                    0
                )

                detection_names.append(
                    f"{name} ({confidence:.2f}%)"
                )

            else:

                detection_names.append(
                    str(detection)
                )

        detection_text = (
            ", ".join(detection_names)
            if detection_names
            else "None"
        )

    else:

        detection_text = str(detections)


    # -------------------------------------------------
    # Create mission log entry
    # -------------------------------------------------

    log_entry = f"""
========================================
Timestamp: {timestamp}
Satellite: {satellite}
Mission: {mission}
Selected Frame: {selected_frame}
Scene: {scene}
Scene Confidence: {scene_confidence}%
Detections: {detection_text}
Priority: {priority}
Priority Score: {priority_score}
Decision: {decision}
Original Size: {original_size} KB
Compressed Size: {compressed_size} KB
Data Reduction: {data_reduction}%
Transmission Status: {transmission_status}
Processing Latency: {latency} ms
========================================
"""


    # -------------------------------------------------
    # Save to mission_log.txt
    # -------------------------------------------------

    with open(
        LOG_FILE,
        "a",
        encoding="utf-8"
    ) as file:

        file.write(log_entry)

    print(
        f"[MISSION LOG] Mission recorded: {selected_frame}"
    )


# =====================================================
# Read Mission Log
# =====================================================

def read_missions():

    if not os.path.exists(LOG_FILE):

        print("No mission log found.")

        return []

    with open(
        LOG_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        content = file.read()

    blocks = content.split(
        "========================================"
    )

    missions = []

    for block in blocks:

        if "Timestamp" not in block:
            continue

        mission = {}

        for line in block.splitlines():

            if ":" not in line:
                continue

            key, value = line.split(
                ":",
                1
            )

            mission[key.strip()] = value.strip()

        missions.append(mission)

    return missions


# =====================================================
# Extract Numeric Size
# =====================================================

def get_size(mission, key):

    value = mission.get(
        key,
        "0"
    )

    match = re.search(
        r"([0-9]+(?:\.[0-9]+)?)",
        value
    )

    if match:

        return float(
            match.group(1)
        )

    return 0.0


# =====================================================
# Calculate Statistics
# =====================================================

def calculate_statistics(missions):

    total_images = len(missions)

    transmitted = 0
    discarded = 0
    successful = 0

    original_data = 0.0
    transmitted_data = 0.0

    for mission in missions:

        decision = mission.get(
            "Decision",
            ""
        ).upper()

        status = mission.get(
            "Transmission Status",
            ""
        ).upper()

        original_size = get_size(
            mission,
            "Original Size"
        )

        compressed_size = get_size(
            mission,
            "Compressed Size"
        )

        original_data += original_size

        if "TRANSMIT" in decision:

            transmitted += 1

            transmitted_data += compressed_size

        elif "DISCARD" in decision:

            discarded += 1

        if (
            "SUCCESS" in status
            or "COMPLETE" in status
        ):

            successful += 1


    # -------------------------------------------------
    # Calculate data reduction
    # -------------------------------------------------

    if original_data > 0:

        data_saved = (
            original_data -
            transmitted_data
        )

        reduction = (
            data_saved /
            original_data
        ) * 100

    else:

        data_saved = 0.0

        reduction = 0.0


    return {
        "total_images": total_images,
        "transmitted": transmitted,
        "discarded": discarded,
        "successful": successful,
        "original_data": original_data,
        "transmitted_data": transmitted_data,
        "data_saved": data_saved,
        "reduction": reduction
    }


# =====================================================
# Display Statistics
# =====================================================

def display_statistics(stats):

    print()
    print("========================================")
    print("      SATELLITE MISSION STATISTICS")
    print("========================================")
    print()

    print(
        f"Images Processed    : "
        f"{stats['total_images']}"
    )

    print(
        f"Images Transmitted  : "
        f"{stats['transmitted']}"
    )

    print(
        f"Images Discarded    : "
        f"{stats['discarded']}"
    )

    print(
        f"Successful Downlinks: "
        f"{stats['successful']}"
    )

    print()

    print(
        f"Original Data       : "
        f"{stats['original_data']:.2f} KB"
    )

    print(
        f"Transmitted Data    : "
        f"{stats['transmitted_data']:.2f} KB"
    )

    print(
        f"Data Saved          : "
        f"{stats['data_saved']:.2f} KB"
    )

    print(
        f"Data Reduction      : "
        f"{stats['reduction']:.2f}%"
    )

    print()
    print("========================================")


# =====================================================
# Main
# =====================================================

if __name__ == "__main__":

    missions = read_missions()

    if len(missions) == 0:

        print("No mission data available.")

    else:

        statistics = calculate_statistics(
            missions
        )

        display_statistics(
            statistics
        )