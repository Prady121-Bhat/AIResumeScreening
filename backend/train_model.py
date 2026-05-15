"""
Train the resume role classifier.

Pipeline:
  1. Generate / load dataset.csv
  2. TF-IDF vectorization  (bigrams, 8000 features)
  3. LinearSVC classifier
  4. Train/test split + metrics
  5. Save model + vectorizer with joblib

Run:
  python train_model.py
"""
import os
import sys
import joblib
import numpy as np
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.pipeline import Pipeline
from sklearn.calibration import CalibratedClassifierCV

# ── ensure we can import ml package when run from backend/ ──────────────────
sys.path.insert(0, os.path.dirname(__file__))

DATASET_PATH = os.path.join(os.path.dirname(__file__), "dataset.csv")
MODEL_DIR = os.path.join(os.path.dirname(__file__), "model")
MODEL_PATH = os.path.join(MODEL_DIR, "resume_classifier.pkl")
VECTORIZER_PATH = os.path.join(MODEL_DIR, "vectorizer.pkl")


def ensure_dataset() -> None:
    """Auto-generate dataset if it doesn't exist or is too small."""
    if not os.path.exists(DATASET_PATH):
        print("Dataset not found — generating...")
        from ml.generate_dataset import generate_dataset
        generate_dataset()
        return

    df = pd.read_csv(DATASET_PATH)
    if len(df) < 500:
        print(f"Dataset too small ({len(df)} rows) — regenerating...")
        from ml.generate_dataset import generate_dataset
        generate_dataset()


def train() -> None:
    ensure_dataset()

    print("\n=== Loading dataset ===")
    df = pd.read_csv(DATASET_PATH)
    print(f"Total samples : {len(df)}")
    print(f"Roles         : {df['category'].nunique()}")
    print(df["category"].value_counts().to_string())

    X = df["resume_text"].astype(str)
    y = df["category"]

    # ── Train / test split ──────────────────────────────────────────────────
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"\nTrain: {len(X_train)}  |  Test: {len(X_test)}")

    # ── Vectorizer ──────────────────────────────────────────────────────────
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        stop_words="english",
        max_features=8000,
        sublinear_tf=True,       # log(1+tf) — reduces impact of high-freq terms
        min_df=2,
        max_df=0.95,
    )

    # ── Classifier — LinearSVC wrapped in CalibratedClassifierCV for proba ─
    base_clf = LinearSVC(max_iter=3000, C=1.0, class_weight="balanced")
    classifier = CalibratedClassifierCV(base_clf, cv=3)

    # ── Fit ─────────────────────────────────────────────────────────────────
    print("\n=== Training model ===")
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    classifier.fit(X_train_vec, y_train)

    # ── Evaluation ──────────────────────────────────────────────────────────
    y_pred = classifier.predict(X_test_vec)
    acc = accuracy_score(y_test, y_pred)

    print(f"\n=== Results ===")
    print(f"Test Accuracy : {acc * 100:.2f}%")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))

    print("Confusion Matrix:")
    cm = confusion_matrix(y_test, y_pred, labels=classifier.classes_)
    print(pd.DataFrame(cm, index=classifier.classes_, columns=classifier.classes_).to_string())

    # ── Cross-validation ────────────────────────────────────────────────────
    print("\n=== 5-Fold Cross Validation ===")
    X_all_vec = vectorizer.transform(X)
    cv_scores = cross_val_score(classifier, X_all_vec, y, cv=5, scoring="accuracy")
    print(f"CV Scores : {np.round(cv_scores * 100, 2)}")
    print(f"Mean CV   : {cv_scores.mean() * 100:.2f}%  ±  {cv_scores.std() * 100:.2f}%")

    # ── Save ────────────────────────────────────────────────────────────────
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(classifier, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)
    print(f"\nModel saved     → {MODEL_PATH}")
    print(f"Vectorizer saved → {VECTORIZER_PATH}")
    print("\n✓ Training complete!")


if __name__ == "__main__":
    train()
