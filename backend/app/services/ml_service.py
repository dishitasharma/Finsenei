
from pathlib import Path
import sys

import pandas as pd
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.category import Category


# Make the project root available when the backend runs
# with its working directory set to backend/.
PROJECT_ROOT = Path(__file__).resolve().parents[3]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml.src.ml_service import FinSenseiMLService


def get_user_expense_dataframe(
    db: Session,
    user_id: int,
    start_date=None,
    end_date=None
):
    query = (
        db.query(
            Transaction.amount,
            Transaction.transaction_date,
            Transaction.type,
            Category.name.label("category")
        )
        .outerjoin(
            Category,
            Transaction.category_id == Category.id
        )
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == "expense"
        )
    )

    # Apply date filters only when provided
    if start_date is not None:
        query = query.filter(
            Transaction.transaction_date >= start_date
        )

    if end_date is not None:
        query = query.filter(
            Transaction.transaction_date <= end_date
        )

    rows = query.order_by(
        Transaction.transaction_date.asc()
    ).all()

    if not rows:
        return pd.DataFrame(columns=[
            "amount",
            "transaction_date",
            "type",
            "category"
        ])

    return pd.DataFrame([
        {
            "amount": float(row.amount),
            "transaction_date": row.transaction_date,
            "type": row.type,
            "category": row.category or "Uncategorized"
        }
        for row in rows
    ])


def classify_transaction(description: str):
    return FinSenseiMLService.classify_transaction(
        description
    )


def classify_transactions(descriptions: list[str]):
    # The classifier loads once and predicts the entire batch.
    from ml.src.classification.predict import predict_categories

    return predict_categories(descriptions)


def get_transaction_anomalies(
    db: Session,
    user_id: int,
    contamination: float = 0.05
):
    transactions = get_user_expense_dataframe(db, user_id)

    result = FinSenseiMLService.detect_unusual_transactions(
        transactions,
        contamination=contamination
    )

    records = result.to_dict(orient="records")

    for record in records:
        record["amount"] = float(record["amount"])
        record["transaction_date"] = (
            record["transaction_date"].isoformat()
        )
        record["anomaly_score"] = float(
            record["anomaly_score"]
        )
        record["is_anomaly"] = bool(record["is_anomaly"])

    return {
        "total_transactions_analyzed": len(records),
        "anomalies_found": sum(
            record["is_anomaly"] for record in records
        ),
        "transactions": records
    }


def get_expense_forecast(
    db: Session,
    user_id: int,
    forecast_months: int = 3
):
    transactions = get_user_expense_dataframe(db, user_id)

    return FinSenseiMLService.forecast_monthly_expenses(
        transactions,
        forecast_months=forecast_months
    )


def get_spending_segments(
    db: Session,
    user_id: int,
    number_of_clusters: int = 3,
    start_date=None,
    end_date=None
):
    transactions = get_user_expense_dataframe(
        db,
        user_id,
        start_date=start_date,
        end_date=end_date
    )

    if transactions.empty:
        return {
            "number_of_categories": 0,
            "number_of_clusters": number_of_clusters,
            "total_transactions": 0,
            "period_start": None,
            "period_end": None,
            "period_type": "custom" if start_date or end_date else "all_time",
            "segments": []
        }

    dates = pd.to_datetime(
        transactions["transaction_date"]
    )

    period_start = dates.min().date().isoformat()
    period_end = dates.max().date().isoformat()

    result = FinSenseiMLService.analyze_spending_segments(
        transactions,
        number_of_clusters=number_of_clusters
    )

    records = result.to_dict(orient="records")

    for record in records:
        record["total_spending"] = float(
            record["total_spending"]
        )
        record["average_transaction"] = float(
            record["average_transaction"]
        )
        record["transaction_count"] = int(
            record["transaction_count"]
        )
        record["cluster"] = int(record["cluster"])

    return {
        "number_of_categories": len(records),
        "number_of_clusters": number_of_clusters,
        "total_transactions": len(transactions),
        "period_start": period_start,
        "period_end": period_end,
        "period_type": "custom" if start_date or end_date else "all_time",
        "segments": records
    }
