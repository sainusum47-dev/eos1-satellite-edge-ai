import os
import cv2

def compress_image(image_path, quality=50):
    """
    Simulates onboard JPEG compression for satellite bandwidth savings.
    Returns: compressed_bytes, compressed_size_kb, data_reduction_percent
    """
    original_size = os.path.getsize(image_path)
    img = cv2.imread(image_path)
    
    if img is None:
        return original_size, round(original_size / 1024.0, 2), 0.0

    # Encode with target JPEG quality
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
    result, enc_img = cv2.imencode('.jpg', img, encode_param)
    
    compressed_size = len(enc_img)
    compressed_size_kb = round(compressed_size / 1024.0, 2)

    reduction_pct = round(((original_size - compressed_size) / original_size) * 100, 2)
    if reduction_pct < 0:
        reduction_pct = 0.0

    return compressed_size, compressed_size_kb, reduction_pct