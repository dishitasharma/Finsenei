from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.user import User
from app.services.analytics_service import (
    get_financial_summary,
    get_category_wise_expenses,
    get_monthly_financial_trends,
    get_daily_spending,
)
from app.services.financial_insights_service import (
    get_spending_insights,
    calculate_financial_health_score,
    get_spending_comparison,
    generate_personalized_recommendations,
)

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


def validate_date_range(
    start_date: date | None,
    end_date: date | None
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="start_date cannot be later than end_date"
        )


@router.get("/summary")
def financial_summary(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    validate_date_range(start_date, end_date)

    return get_financial_summary(
        db=db,
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date
    )


@router.get("/categories")
def category_breakdown(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    validate_date_range(start_date, end_date)

    return get_category_wise_expenses(
        db=db,
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date
    )


@router.get("/monthly-trends")
def monthly_trends(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    validate_date_range(start_date, end_date)

    return get_monthly_financial_trends(
        db=db,
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date
    )


@router.get("/daily-spending")
def daily_spending(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    validate_date_range(start_date, end_date)

    return get_daily_spending(
        db=db,
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date
    )

@router.get("/insights")
def spending_insights(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_spending_insights(
        db=db,
        user_id=current_user.id
    )

@router.get("/health-score")
def financial_health_score(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return calculate_financial_health_score(
        db=db,
        user_id=current_user.id
    )

@router.get("/recommendations")
def personalized_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return generate_personalized_recommendations(
        db=db,
        user_id=current_user.id
    )

@router.get("/spending-comparison")
def spending_comparison(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_spending_comparison(
        db=db,
        user_id=current_user.id
    )