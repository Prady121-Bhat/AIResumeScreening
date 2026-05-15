"""
Role prediction service.

Loads the trained LinearSVC + TF-IDF pipeline and exposes predict_role().
The model is loaded once at module import time (singleton pattern).
"""
import os
import joblib
from typing import Tuple

_BASE = os.path.dirname(os.path.dirname(__file__))
_MODEL_PATH = os.path.join(_BASE, "model", "resume_classifier.pkl")
_VEC_PATH = os.path.join(_BASE, "model", "vectorizer.pkl")

# ── Lazy-load model ──────────────────────────────────────────────────────────
_model = None
_vectorizer = None


def _load_model():
    global _model, _vectorizer
    if _model is None:
        if not os.path.exists(_MODEL_PATH):
            raise FileNotFoundError(
                "Model not found. Run: python train_model.py"
            )
        _model = joblib.load(_MODEL_PATH)
        _vectorizer = joblib.load(_VEC_PATH)


def predict_role(resume_text: str) -> Tuple[str, float, dict]:
    """
    Predict the job role from resume text.

    Args:
        resume_text: Raw resume text (will be lowercased internally).

    Returns:
        Tuple of (predicted_role, confidence_percent, all_probabilities_dict)
    """
    _load_model()

    text_lower = resume_text.lower()
    vec = _vectorizer.transform([text_lower])

    prediction: str = _model.predict(vec)[0]
    probabilities = _model.predict_proba(vec)[0]
    classes = _model.classes_

    confidence = round(float(max(probabilities)) * 100, 2)

    # Build full probability map for all roles
    prob_map = {
        cls: round(float(prob) * 100, 2)
        for cls, prob in zip(classes, probabilities)
    }

    return prediction, confidence, prob_map
