import joblib

from src.preprocess import clean_text
from src.embed import embed
from src.urgent import detect_urgent
from src.sentiment import analyze_sentiment


# Load trained models
dept_model = joblib.load("models/dept_classifier.pkl")
priority_model = joblib.load("models/priority_classifier.pkl")


def predict_complaint(complaint):
    cleaned_text = clean_text(complaint)

    if not cleaned_text:
        return {"error": "Please enter a valid complaint."}

    # Generate text embedding
    features = embed([cleaned_text])

    # Predict department and priority
    department = dept_model.predict(features)[0]
    priority = priority_model.predict(features)[0]

    # Detect urgency and sentiment
    urgent = detect_urgent(complaint)
    sentiment = analyze_sentiment(complaint)

    return {
        "complaint": complaint,
        "department": department,
        "priority": priority,
        "urgent": urgent,
        "sentiment": sentiment
    }


if __name__ == "__main__":
    complaint = input("Enter your complaint: ")
    result = predict_complaint(complaint)

    print("\n--- Complaint Analysis ---")
    for key, value in result.items():
        print(f"{key.capitalize()}: {value}")