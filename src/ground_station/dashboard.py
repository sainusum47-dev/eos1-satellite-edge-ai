import os
import re


# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LOG_FILE = os.path.join(
    BASE_DIR,
    "mission_log.txt"
)

RECEIVED_FOLDER = os.path.join(
    BASE_DIR,
    "received_images"
)


# =====================================================
# READ MISSION LOG
# =====================================================

def read_latest_mission():

    if not os.path.exists(LOG_FILE):

        return None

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

            key, value = line.split(
                ":",
                1
            )

            mission[key.strip()] = value.strip()

        missions.append(mission)

    if len(missions) == 0:

        return None

    return missions[-1]


# =====================================================
# READ ALL MISSIONS
# =====================================================

def read_all_missions():

    if not os.path.exists(LOG_FILE):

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

            key, value = line.split(
                ":",
                1
            )

            mission[key.strip()] = value.strip()

        missions.append(mission)

    return missions


# =====================================================
# GET RECEIVED IMAGES
# =====================================================

def get_received_images():

    if not os.path.exists(
        RECEIVED_FOLDER
    ):

        return []

    files = []

    for filename in os.listdir(
        RECEIVED_FOLDER
    ):

        filepath = os.path.join(
            RECEIVED_FOLDER,
            filename
        )

        if os.path.isfile(filepath):

            if filename.lower().endswith(
                (".jpg", ".jpeg", ".png")
            ):

                files.append(filename)

    return files


# =====================================================
# GET IMAGE SIZE
# =====================================================

def get_file_size(filename):

    filepath = os.path.join(
        RECEIVED_FOLDER,
        filename
    )

    if not os.path.exists(filepath):

        return 0.0

    return os.path.getsize(filepath) / 1024


# =====================================================
# DISPLAY HEADER
# =====================================================

def display_header():

    print()
    print("================================================")
    print("        EARTH OBSERVATION GROUND STATION")
    print("================================================")
    print()

    print(
        "Mission   : Earth Observation Satellite"
    )

    print(
        "Satellite : EOS-1"
    )

    print(
        "Status    : CONNECTED"
    )

    print()


# =====================================================
# DISPLAY MISSION STATISTICS
# =====================================================

def display_statistics(missions):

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

        original = mission.get(
            "Original Size",
            "0"
        )

        compressed = mission.get(
            "Compressed Size",
            "0"
        )

        original_match = re.search(
            r"([0-9]+(?:\.[0-9]+)?)",
            original
        )

        compressed_match = re.search(
            r"([0-9]+(?:\.[0-9]+)?)",
            compressed
        )

        if original_match:

            original_data += float(
                original_match.group(1)
            )

        if "TRANSMIT" in decision:

            transmitted += 1

            if compressed_match:

                transmitted_data += float(
                    compressed_match.group(1)
                )

        elif "DISCARD" in decision:

            discarded += 1

        if status == "SUCCESS":

            successful += 1


    data_saved = (
        original_data
        - transmitted_data
    )

    if original_data > 0:

        reduction = (
            data_saved
            / original_data
        ) * 100

    else:

        reduction = 0.0


    print("--------------------------------------------")
    print("MISSION STATISTICS")
    print("--------------------------------------------")

    print(
        f"Images Processed     : "
        f"{len(missions)}"
    )

    print(
        f"Images Transmitted   : "
        f"{transmitted}"
    )

    print(
        f"Images Discarded     : "
        f"{discarded}"
    )

    print(
        f"Successful Downlinks : "
        f"{successful}"
    )

    print()

    print(
        f"Original Data        : "
        f"{original_data:.2f} KB"
    )

    print(
        f"Transmitted Data     : "
        f"{transmitted_data:.2f} KB"
    )

    print(
        f"Data Saved           : "
        f"{data_saved:.2f} KB"
    )

    print(
        f"Data Reduction       : "
        f"{reduction:.2f}%"
    )

    print()


# =====================================================
# DISPLAY LATEST MISSION
# =====================================================

def display_latest_mission(mission):

    print("--------------------------------------------")
    print("LATEST MISSION")
    print("--------------------------------------------")

    if mission is None:

        print(
            "No mission information available."
        )

        return


    print(
        f"Timestamp            : "
        f"{mission.get('Timestamp', 'N/A')}"
    )

    print(
        f"Scene                : "
        f"{mission.get('Scene', 'N/A')}"
    )

    print(
        f"Scene Confidence     : "
        f"{mission.get('Scene Confidence', 'N/A')}"
    )

    print(
        f"Priority Level       : "
        f"{mission.get('Priority Level', 'N/A')}"
    )

    print(
        f"Priority Score       : "
        f"{mission.get('Priority Score', 'N/A')}"
    )

    print(
        f"Decision             : "
        f"{mission.get('Decision', 'N/A')}"
    )

    print(
        f"Transmission Status  : "
        f"{mission.get('Transmission Status', 'N/A')}"
    )

    print()


# =====================================================
# DISPLAY RECEIVED IMAGES
# =====================================================

def display_received_images():

    images = get_received_images()

    print("--------------------------------------------")
    print("RECEIVED IMAGE FILES")
    print("--------------------------------------------")

    if len(images) == 0:

        print(
            "No images received."
        )

        print()

        return


    for image in images:

        size = get_file_size(
            image
        )

        print(
            f"{image:<30}"
            f"{size:.2f} KB"
        )

    print()

    print(
        f"Total Received Images : "
        f"{len(images)}"
    )

    print()


# =====================================================
# GROUND STATION STATUS
# =====================================================

def display_ground_station_status():

    images = get_received_images()

    print("--------------------------------------------")
    print("GROUND STATION STATUS")
    print("--------------------------------------------")

    if len(images) > 0:

        print(
            "Image Reception : ACTIVE"
        )

        print(
            "Downlink        : SUCCESS"
        )

        print(
            "Storage         : ACTIVE"
        )

    else:

        print(
            "Image Reception : WAITING"
        )

        print(
            "Downlink        : NO DATA"
        )

        print(
            "Storage         : ACTIVE"
        )

    print()


# =====================================================
# MAIN DASHBOARD
# =====================================================

if __name__ == "__main__":

    missions = read_all_missions()

    latest_mission = read_latest_mission()


    display_header()

    display_statistics(
        missions
    )

    display_latest_mission(
        latest_mission
    )

    display_received_images()

    display_ground_station_status()


    print("================================================")
    print("       GROUND STATION DASHBOARD ACTIVE")
    print("================================================")
    print()