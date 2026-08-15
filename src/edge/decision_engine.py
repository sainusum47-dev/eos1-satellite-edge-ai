IMPORTANT_OBJECTS = [
    "car",
    "truck",
    "bus",
    "airplane",
    "ship",
    "train",
]

MIN_CONFIDENCE = 0.40

def should_transmit(detections):
    """
    Checks if any detected object matches important target list
    with confidence >= MIN_CONFIDENCE.
    """
    if not detections:
        return False
    for d in detections:
        obj_name = d.get("object", "").lower()
        conf = d.get("confidence", 0.0)
        if obj_name in IMPORTANT_OBJECTS and conf >= MIN_CONFIDENCE:
            return True
    return False

def evaluate_decision(priority_score, detections):
    """
    Determines downlink action based on priority score and object detections.
    Returns: 'TRANSMIT', 'COMPRESS_AND_TRANSMIT', or 'DISCARD'
    """
    has_targets = should_transmit(detections)
    
    if priority_score >= 70 or has_targets:
        return "TRANSMIT"
    elif priority_score >= 40:
        return "COMPRESS_AND_TRANSMIT"
    else:
        return "DISCARD (LOW PRIORITY)"