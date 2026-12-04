
from pathlib import Path
import json

import joblib
import pandas as pd

from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import (
    StratifiedKFold,
    cross_validate,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC


# Resolve project directories
ML_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = ML_DIR / "data" / "raw" / "transaction_training_data.csv"
MODEL_DIR = ML_DIR / "models"

MODEL_PATH = MODEL_DIR / "transaction_classifier.joblib"
METRICS_PATH = MODEL_DIR / "classification_metrics.json"


RANDOM_STATE = 42
TEST_SIZE = 0.20
CV_FOLDS = 5


def load_dataset():
    df = pd.read_csv(DATA_PATH)

    required_columns = {"description", "category"}

    if not required_columns.issubset(df.columns):
        raise ValueError(
            "Dataset must contain description and category columns."
        )

    df = df.dropna(subset=["description", "category"]).copy()

    df["description"] = df["description"].astype(str).str.strip()
    df["category"] = df["category"].astype(str).str.strip()

    df = df[
        (df["description"] != "")
        & (df["category"] != "")
    ]

    if df["category"].nunique() < 2:
        raise ValueError("At least two categories are required.")

    if df["category"].value_counts().min() < CV_FOLDS:
        raise ValueError(
            f"Each category needs at least {CV_FOLDS} examples "
            "for stratified cross-validation."
        )

    return df


def build_models():
    logistic_regression = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                strip_accents="unicode",
                ngram_range=(1, 2),
                sublinear_tf=True
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                random_state=RANDOM_STATE
            )
        )
    ])

    calibrated_svm = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                strip_accents="unicode",
                ngram_range=(1, 2),
                sublinear_tf=True
            )
        ),
        (
            "classifier",
            CalibratedClassifierCV(
                estimator=LinearSVC(
                    class_weight="balanced",
                    random_state=RANDOM_STATE
                ),
                method="sigmoid",
                cv=3
            )
        )
    ])

    return {
        "logistic_regression": logistic_regression,
        "calibrated_linear_svm": calibrated_svm
    }


def train_classifier():
    df = load_dataset()

    X = df["description"]
    y = df["category"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y
    )

    models = build_models()

    cv = StratifiedKFold(
        n_splits=CV_FOLDS,
        shuffle=True,
        random_state=RANDOM_STATE
    )

    scoring = {
        "accuracy": "accuracy",
        "macro_f1": "f1_macro"
    }

    model_results = {}

    print("Comparing classification models...\n")

    for model_name, model in models.items():
        scores = cross_validate(
            model,
            X_train,
            y_train,
            cv=cv,
            scoring=scoring,
            n_jobs=-1
        )

        mean_macro_f1 = float(scores["test_macro_f1"].mean())

        model_results[model_name] = {
            "model": model,
            "mean_macro_f1": mean_macro_f1,
            "mean_accuracy": float(scores["test_accuracy"].mean()),
            "macro_f1_std": float(scores["test_macro_f1"].std())
        }

        print(f"Model: {model_name}")
        print(
            f"  Cross-validation accuracy: "
            f"{scores['test_accuracy'].mean():.2%}"
        )
        print(
            f"  Cross-validation macro F1: "
            f"{mean_macro_f1:.4f}"
        )
        print(
            f"  Macro F1 standard deviation: "
            f"{scores['test_macro_f1'].std():.4f}\n"
        )

    best_model_name = max(
        model_results,
        key=lambda name: model_results[name]["mean_macro_f1"]
    )

    best_model = model_results[best_model_name]["model"]

    print(f"Selected model: {best_model_name}\n")
    print("Training selected model on the training split...")

    best_model.fit(X_train, y_train)

    predictions = best_model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    macro_f1 = f1_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    report = classification_report(
        y_test,
        predictions,
        output_dict=True,
        zero_division=0
    )

    labels = sorted(y.unique())

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=labels
    )

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(best_model, MODEL_PATH)

    metrics = {
        "dataset_size": int(len(df)),
        "training_samples": int(len(X_train)),
        "testing_samples": int(len(X_test)),
        "number_of_categories": int(y.nunique()),
        "selected_model": best_model_name,
        "cross_validation": {
            name: {
                "mean_accuracy": round(result["mean_accuracy"], 4),
                "mean_macro_f1": round(result["mean_macro_f1"], 4),
                "macro_f1_std": round(result["macro_f1_std"], 4)
            }
            for name, result in model_results.items()
        },
        "test_metrics": {
            "accuracy": round(float(accuracy), 4),
            "macro_f1": round(float(macro_f1), 4)
        },
        "classification_report": report,
        "confusion_matrix": {
            "labels": labels,
            "values": matrix.tolist()
        }
    }

    with open(METRICS_PATH, "w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)

    print("\nFinal Test Results")
    print("------------------")
    print(f"Dataset size: {len(df)}")
    print(f"Training samples: {len(X_train)}")
    print(f"Testing samples: {len(X_test)}")
    print(f"Selected model: {best_model_name}")
    print(f"Test accuracy: {accuracy:.2%}")
    print(f"Test macro F1: {macro_f1:.4f}")

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    print(f"Model saved to: {MODEL_PATH}")
    print(f"Metrics saved to: {METRICS_PATH}")


if __name__ == "__main__":
    train_classifier()
