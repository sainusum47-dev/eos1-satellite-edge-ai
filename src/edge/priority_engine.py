HIGH_PRIORITY_SCENES = ["Highway", "Industrial", "Residential", "River", "SeaLake"]

def calculate_priority(scene, confidence, detections=None):
    """
    Calculates numerical priority score (0-100) and priority level (HIGH, MEDIUM, LOW).
    Accepts scene, confidence, and optional detections list.
    """
    if detections is None:
        detections = []

    score = 30  # Base score for general terrain

    # Boost score for high-priority terrain types
    if scene in HIGH_PRIORITY_SCENES:
        score += 30

    # Boost score based on classification confidence
    score += int(float(confidence) * 20)

    # Boost score if targets/objects were detected by YOLO
    if detections:
        score += 20

    # Cap maximum score at 100
    score = min(score, 100)

    # Determine priority category
    if score >= 75:
        priority_level = "HIGH"
    elif score >= 45:
        priority_level = "MEDIUM"
    else:
        priority_level = "LOW"

    return priority_level, score