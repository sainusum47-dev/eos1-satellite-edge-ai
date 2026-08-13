import os
import re


# =====================================================
# MISSION STATISTICS
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LOG_FILE = os.path.join(
    BASE_DIR,
    "mission_log.txt"
)


# =====================================================
# READ MISSION LOG
# =====================================================

def read_missions():

    if not os.path.exists(LOG_FILE):

        print("No mission log found.")

        return []

    with open(LOG_FILE, "r") as file:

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

            key, value = line.split(":", 1)

            mission[key.strip()] = value.strip()

        missions.append(mission)

    return missions


# =====================================================
# GET NUMERIC SIZE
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
# CALCULATE STATISTICS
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

        # Total original data processed
        original_data += original_size

        # Transmission statistics
        if "TRANSMIT" in decision:

            transmitted += 1

            transmitted_data += compressed_size

        elif "DISCARD" in decision:

            discarded += 1

        # Successful transmission
        if status == "SUCCESS":

            successful += 1


    # =================================================
    # DATA REDUCTION
    # =================================================

    if original_data > 0:

        data_saved = (
            original_data
            - transmitted_data
        )

        reduction = (
            data_saved
            / original_data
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
# DISPLAY STATISTICS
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
# MAIN PROGRAM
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