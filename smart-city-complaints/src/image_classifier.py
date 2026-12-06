import streamlit as st

CATEGORIES = [
    "waterlogging",
    "fire incident",
    "unauthorised construction",
    "road damage",
    "garbage dumping",
    "streetlight problem",
    "other civic issue"
]


@st.cache_resource
def load_model():
    # Import here (not at top) to avoid clashing with src/pipeline.py
    from transformers import pipeline as hf_pipeline
    return hf_pipeline(
        "zero-shot-image-classification",
        model="openai/clip-vit-base-patch32"
    )


def classify_image(image):
    classifier = load_model()
    return classifier(
        image,
        candidate_labels=CATEGORIES
    )