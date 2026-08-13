# ============================================================
# EOS-1 MISSION DECISION ENGINE
# ============================================================


# Objects that are important enough
# to prioritize for satellite downlink.

IMPORTANT_OBJECTS = [
    "car",
    "truck",
    "bus",
    "airplane",
    "ship",
    "train",
]


# Minimum YOLO confidence required
# before an object affects the mission decision.

MIN_CONFIDENCE = 0.40


# ============================================================
# CHECK IMPORTANT OBJECTS
# ============================================================

def should_transmit(detections):

    if not detections:
        return False


    for obj in detections:

        name = str(
            obj.get("class", "")
        ).lower()

        conf = float(
            obj.get("confidence", 0)
        )


        if (
            name in IMPORTANT_OBJECTS
            and conf >= MIN_CONFIDENCE
        ):

            return True


    return False


# ============================================================
# CALCULATE MISSION PRIORITY
# ============================================================

def calculate_priority(
    scene,
    scene_confidence,
    detections
):

    score = 0


    # --------------------------------------------------------
    # SCENE CONTRIBUTION
    # --------------------------------------------------------

    scene_confidence = float(
        scene_confidence
    )


    # High-confidence AI classification
    # increases mission confidence.

    if scene_confidence >= 0.80:

        score += 20

    elif scene_confidence >= 0.60:

        score += 15

    elif scene_confidence >= 0.40:

        score += 10


    # --------------------------------------------------------
    # YOLO OBJECT CONTRIBUTION
    # --------------------------------------------------------

    important_count = 0
    highest_object_confidence = 0.0


    for obj in detections or []:

        name = str(
            obj.get("class", "")
        ).lower()

        conf = float(
            obj.get("confidence", 0)
        )


        if (
            name in IMPORTANT_OBJECTS
            and conf >= MIN_CONFIDENCE
        ):

            important_count += 1

            highest_object_confidence = max(
                highest_object_confidence,
                conf
            )


    # Add points for important detections.

    score += min(
        important_count * 20,
        40
    )


    # --------------------------------------------------------
    # OBJECT CONFIDENCE
    # --------------------------------------------------------

    if highest_object_confidence >= 0.80:

        score += 20

    elif highest_object_confidence >= 0.60:

        score += 15

    elif highest_object_confidence >= 0.40:

        score += 10


    # --------------------------------------------------------
    # LIMIT SCORE
    # --------------------------------------------------------

    score = min(
        score,
        100
    )


    # --------------------------------------------------------
    # PRIORITY LEVEL
    # --------------------------------------------------------

    if score >= 70:

        priority = "HIGH"

    elif score >= 40:

        priority = "MEDIUM"

    else:

        priority = "LOW"


    # --------------------------------------------------------
    # TRANSMISSION DECISION
    # --------------------------------------------------------

    transmit = should_transmit(
        detections or []
    )


    if transmit:

        decision = (
            "TRANSMIT IMMEDIATELY"
        )

    elif priority == "HIGH":

        decision = (
            "TRANSMIT WHEN AVAILABLE"
        )

    elif priority == "MEDIUM":

        decision = (
            "TRANSMIT WHEN AVAILABLE"
        )

    else:

        decision = (
            "DEFER TRANSMISSION"
        )


    return {
        "priority": priority,
        "priority_score": score,
        "decision": decision
    }