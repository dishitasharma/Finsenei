
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.user import User
from app.schemas.ml import (
    TransactionClassificationRequest,
    BatchClassificationRequest,
    TransactionClassificationResponse,
    BatchClassificationResponse,
)
from app.services.ml_service import (
    classify_transaction,
    classify_transactions,
    get_transaction_anomalies,
    get_expense_forecast,
    get_spending_segments,
)


router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning"]
)


def handle_ml_error(error):
    if isinstance(error, FileNotFoundError):
        raise HTTPException(
            status_code=503,
            detail="ML model is not available. Train the model first."
        )

    if isinstance(error, ValueError):
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    raise error


@router.post(
    "/classify",
    response_model=TransactionClassificationResponse
)
def classify_single_transaction(
    request: TransactionClassificationRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        return classify_transaction(request.description)
    except (ValueError, FileNotFoundError) as error:
        handle_ml_error(error)


@router.post(
    "/classify/batch",
    response_model=BatchClassificationResponse
)
def classify_transaction_batch(
    request: BatchClassificationRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        predictions = classify_transactions(
            request.descriptions
        )

        return {
            "total": len(predictions),
            "needs_review_count": sum(
                item["needs_review"] for item in predictions
            ),
            "predictions": predictions
        }
    except (ValueError, FileNotFoundError) as error:
        handle_ml_error(error)


@router.get("/anomalies")
def transaction_anomalies(
    contamination: float = Query(
        default=0.05,
        gt=0,
        lt=0.5
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return get_transaction_anomalies(
            db=db,
            user_id=current_user.id,
            contamination=contamination
        )
    except (ValueError, FileNotFoundError) as error:
        handle_ml_error(error)


@router.get("/forecast")
def monthly_expense_forecast(
    forecast_months: int = Query(
        default=3,
        ge=1,
        le=12
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return get_expense_forecast(
            db=db,
            user_id=current_user.id,
            forecast_months=forecast_months
        )
    except (ValueError, FileNotFoundError) as error:
        handle_ml_error(error)


@router.get("/segments")
def spending_segments(
    number_of_clusters: int = Query(
        default=3,
        ge=2,
        le=3
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return get_spending_segments(
            db=db,
            user_id=current_user.id,
            number_of_clusters=number_of_clusters
        )
    except (ValueError, FileNotFoundError) as error:
        handle_ml_error(error)
