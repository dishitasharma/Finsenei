
import unittest

import pandas as pd

from ml.src.anomaly_detection.detect_anomalies import (
    detect_anomalies,
)
from ml.src.forecasting.forecast_expenses import (
    forecast_expenses,
)
from ml.src.segmentation.segment_spending import (
    segment_spending,
)
from ml.src.ml_service import FinSenseiMLService


class TestFinSenseiML(unittest.TestCase):

    def setUp(self):
        self.transaction_history = pd.DataFrame({
            "amount": [
                120, 250, 180, 300, 220, 150, 275, 190, 210, 230,
                160, 280, 200, 240, 170, 260, 195, 215, 185, 125,
                50000
            ],
            "transaction_date": pd.date_range(
                start="2026-01-01",
                periods=21,
                freq="D"
            )
        })

        self.forecast_history = pd.DataFrame({
            "amount": [
                12000, 15000, 14000, 16000, 15500, 17000,
                16500, 18000, 17500, 19000, 18500, 20000
            ],
            "type": ["expense"] * 12,
            "transaction_date": pd.date_range(
                start="2025-01-01",
                periods=12,
                freq="MS"
            )
        })

        self.segmentation_history = pd.DataFrame({
            "amount": [
                500, 700, 300, 1200, 1500, 900,
                3000, 3500, 2500, 400, 450, 600,
                5000, 5500, 4500, 800, 900, 1000
            ],
            "category": [
                "Food & Dining", "Food & Dining", "Food & Dining",
                "Shopping", "Shopping", "Shopping",
                "Rent & Housing", "Rent & Housing", "Rent & Housing",
                "Transport", "Transport", "Transport",
                "Healthcare", "Healthcare", "Healthcare",
                "Healthcare", "Transport", "Food & Dining"
            ],
            "type": ["expense"] * 18
        })

    def test_anomaly_detection(self):
        result = detect_anomalies(self.transaction_history)

        self.assertEqual(len(result), 21)
        self.assertIn("is_anomaly", result.columns)
        self.assertTrue(
            result.iloc[-1]["is_anomaly"]
        )

    def test_anomaly_rejects_insufficient_history(self):
        with self.assertRaises(ValueError):
            detect_anomalies(
                self.transaction_history.head(10)
            )

    def test_forecasting(self):
        result = forecast_expenses(
            self.forecast_history,
            forecast_months=3
        )

        self.assertEqual(len(result["predictions"]), 3)
        self.assertIn("evaluation", result)
        self.assertGreaterEqual(
            result["evaluation"]["model_mae"], 0
        )

    def test_forecasting_rejects_short_history(self):
        with self.assertRaises(ValueError):
            forecast_expenses(
                self.forecast_history.head(5)
            )

    def test_spending_segmentation(self):
        result = segment_spending(
            self.segmentation_history,
            number_of_clusters=3
        )

        self.assertEqual(len(result), 5)
        self.assertIn("spending_profile", result.columns)

    def test_segmentation_rejects_invalid_cluster_count(self):
        with self.assertRaises(ValueError):
            segment_spending(
                self.segmentation_history,
                number_of_clusters=1
            )

    def test_unified_service_imports(self):
        self.assertTrue(
            callable(FinSenseiMLService.classify_transaction)
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
