URGENT_KEYWORDS = [
    "emergency", "urgent", "danger", "fire", "accident",
    "burst", "flooding", "sparking", "electric shock",
    "blaze", "killed", "death", "collapse", "gutted"
]

def detect_urgent(text):
    text = text.lower()
    for keyword in URGENT_KEYWORDS:
        if keyword in text:
            return True
    return False