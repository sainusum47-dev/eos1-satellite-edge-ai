HIGH_PRIORITY_SCENES = [
    "Residential",
    "Industrial",
    "Highway"
]

MEDIUM_PRIORITY_SCENES = [
    "River",
    "AnnualCrop",
    "PermanentCrop"
]

LOW_PRIORITY_SCENES = [
    "Forest",
    "Pasture",
    "HerbaceousVegetation",
    "SeaLake"
]


def calculate_priority(scene, detections):

    score = 0

    # Scene contribution
    if scene in HIGH_PRIORITY_SCENES:
        score += 60
    elif scene in MEDIUM_PRIORITY_SCENES:
        score += 30
    else:
        score += 10

    # Object contribution
    score += len(detections) * 20

    # Updated thresholds
    if score >= 60:
        return "HIGH", score
    elif score >= 30:
        return "MEDIUM", score
    else:
        return "LOW", score