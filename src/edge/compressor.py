import os
import cv2


def compress_image(image_path):

    # -------------------------------------------------
    # Output folder
    # -------------------------------------------------

    output_folder = "../compressed"

    os.makedirs(output_folder, exist_ok=True)

    # -------------------------------------------------
    # Read original image
    # -------------------------------------------------

    image = cv2.imread(image_path)

    if image is None:
        print("ERROR: Could not read image.")
        return None

    # -------------------------------------------------
    # Create output filename
    # -------------------------------------------------

    filename = os.path.splitext(os.path.basename(image_path))[0]

    output_path = os.path.join(
        output_folder,
        filename + "_compressed.jpg"
    )

    # -------------------------------------------------
    # JPEG compression
    # -------------------------------------------------

    success = cv2.imwrite(
        output_path,
        image,
        [cv2.IMWRITE_JPEG_QUALITY, 60]
    )

    if not success:
        print("ERROR: Compression failed.")
        return None

    # -------------------------------------------------
    # Calculate file sizes
    # -------------------------------------------------

    original_size = os.path.getsize(image_path)
    compressed_size = os.path.getsize(output_path)

    original_kb = original_size / 1024
    compressed_kb = compressed_size / 1024

    if original_size > 0:
        reduction = (
            (original_size - compressed_size)
            / original_size
        ) * 100
    else:
        reduction = 0

    # -------------------------------------------------
    # Display compression information
    # -------------------------------------------------

    print("\nCompression Complete")
    print("------------------------")
    print(f"Original Size   : {original_kb:.2f} KB")
    print(f"Compressed Size : {compressed_kb:.2f} KB")
    print(f"Data Reduction  : {reduction:.2f}%")
    print(f"Saved           : {output_path}")

    return output_path