
from pathlib import Path
import sys

ML_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ML_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from classification.predict import predict_category
from anomaly_detection.detect_anomalies import detect_anomalies
from forecasting.forecast_expenses import forecast_expenses
from segmentation.segment_spending import segment_spending


class FinSenseiMLService:

    @staticmethod
    def classify_transaction(description):
        return predict_category(description)

    @staticmethod
    def detect_unusual_transactions(
        transactions,
        contamination=0.05
    ):
        return detect_anomalies(
            transactions,
            contamination=contamination
        )

    @staticmethod
    def forecast_monthly_expenses(
        transactions,
        forecast_months=3
    ):
        return forecast_expenses(
            transactions,
            forecast_months=forecast_months
        )

    @staticmethod
    def analyze_spending_segments(
        transactions,
        number_of_clusters=3
    ):
        return segment_spending(
            transactions,
            number_of_clusters=number_of_clusters
        )
