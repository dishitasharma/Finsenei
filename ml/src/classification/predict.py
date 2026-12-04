
from functools import lru_cache
from pathlib import Path

import joblib


ML_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = ML_DIR / "models" / "transaction_classifier.joblib"

CONFIDENCE_THRESHOLD = 0.60


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Transaction classifier not found. "
            "Run train_classifier.py first."
        )

    return joblib.load(MODEL_PATH)


def predict_categories(descriptions):
    if not descriptions:
        raise ValueError("At least one description is required.")

    cleaned = []

    for description in descriptions:
        if not isinstance(description, str) or not description.strip():
            raise ValueError(
                "Every transaction description must be non-empty."
            )

        cleaned.append(description.strip())

    model = load_model()
    probability_matrix = model.predict_proba(cleaned)
    classes = model.classes_

    results = []

    for description, probabilities in zip(
        cleaned, probability_matrix
    ):
        best_index = probabilities.argmax()
        suggested_category = str(classes[best_index])
        confidence = float(probabilities[best_index])
        needs_review = confidence < CONFIDENCE_THRESHOLD

        results.append({
            "description": description,
            "predicted_category": (
                "Needs Review" if needs_review
                else suggested_category
            ),
            "suggested_category": suggested_category,
            "confidence": round(confidence, 4),
            "confidence_percentage": round(
                confidence * 100, 2
            ),
            "needs_review": needs_review
        })

    return results


def predict_category(description):
    return predict_categories([description])[0]


if __name__ == "__main__":
    examples = [
        "SWIGGY FOOD ORDER",
        "UBER CAB PAYMENT",
        "ELECTRICITY BILL PAYMENT",
        "AMAZON ONLINE PURCHASE"
    ]

    for prediction in predict_categories(examples):
        print(prediction)
