from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict


class BudgetCreate(BaseModel):
    category_id: int = Field(gt=0)
    amount: Decimal = Field(
        gt=0,
        max_digits=14,
        decimal_places=2
    )
    period_start: date
    period_end: date


class BudgetUpdate(BaseModel):
    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=14,
        decimal_places=2
    )
    period_start: date | None = None
    period_end: date | None = None


class BudgetResponse(BaseModel):
    id: int
    category_id: int
    amount: Decimal
    period_start: date
    period_end: date
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BudgetProgressResponse(BaseModel):
    budget_id: int
    category_id: int
    category_name: str
    budget_amount: Decimal
    spent_amount: Decimal
    remaining_amount: Decimal
    usage_percentage: float
    status: str
    period_start: date
    period_end: date

    model_config = ConfigDict(from_attributes=True)