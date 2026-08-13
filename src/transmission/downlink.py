import os
import shutil
from datetime import datetime


def transmit_image(compressed_image_path):

    # -------------------------------------------------
    # Project root
    # -------------------------------------------------

    project_root = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..")
    )

    # -------------------------------------------------
    # Ground Station received-images folder
    # -------------------------------------------------

    ground_station_folder = os.path.join(
        project_root,
        "src",
        "ground_station",
        "received_images"
    )

    os.makedirs(ground_station_folder, exist_ok=True)

    # -------------------------------------------------
    # Check compressed image
    # -------------------------------------------------

    if not os.path.exists(compressed_image_path):

        print("Transmission failed.")
        print("Compressed image not found:")
        print(compressed_image_path)

        return False

    # -------------------------------------------------
    # Destination
    # -------------------------------------------------

    filename = os.path.basename(compressed_image_path)

    destination = os.path.join(
        ground_station_folder,
        filename
    )

    # -------------------------------------------------
    # Simulated satellite-to-ground transmission
    # -------------------------------------------------

    print("\n=====================================")
    print(" SATELLITE → GROUND STATION LINK")
    print("=====================================")

    print("Transmission started...")
    print("File :", filename)

    shutil.copy2(
        compressed_image_path,
        destination
    )

    # -------------------------------------------------
    # Verify transmission
    # -------------------------------------------------

    if os.path.exists(destination):

        size_kb = os.path.getsize(destination) / 1024

        print("Transmission successful!")
        print(f"Received Size : {size_kb:.2f} KB")
        print("Ground Station received the image.")
        print("Saved to :", destination)
        print("Time :", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

        return True

    else:

        print("Transmission failed.")

        return False