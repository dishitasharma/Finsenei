
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict


class SavingsGoalCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=500)
    target_amount: Decimal = Field(
        gt=0,
        max_digits=14,
        decimal_places=2
    )
    target_date: date | None = None


class SavingsGoalUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )
    description: str | None = Field(default=None, max_length=500)
    target_amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=14,
        decimal_places=2
    )
    target_date: date | None = None


class SavingsContribution(BaseModel):
    amount: Decimal = Field(
        gt=0,
        max_digits=14,
        decimal_places=2
    )
    note: str | None = Field(
        default=None,
        max_length=255
    )


class SavingsGoalResponse(BaseModel):
    id: int
    name: str
    description: str | None
    target_amount: Decimal
    current_amount: Decimal
    target_date: date | None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SavingsGoalProgressResponse(BaseModel):
    goal_id: int
    name: str
    target_amount: Decimal
    current_amount: Decimal
    remaining_amount: Decimal
    progress_percentage: float
    target_date: date | None
    days_remaining: int | None
    status: str

    model_config = ConfigDict(from_attributes=True)

class SavingsContributionResponse(BaseModel):
    id: int
    goal_id: int
    amount: Decimal
    note: str | None
    contributed_at: datetime

    model_config = ConfigDict(from_attributes=True)