
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class TransactionCreate(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=14, decimal_places=2)
    description: str = Field(min_length=1, max_length=500)
    transaction_date: date
    type: Literal["income", "expense"]
    category_id: int | None = None


class TransactionUpdate(BaseModel):
    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=14,
        decimal_places=2
    )
    description: str | None = Field(
        default=None,
        min_length=1,
        max_length=500
    )
    transaction_date: date | None = None
    type: Literal["income", "expense"] | None = None
    category_id: int | None = None


class TransactionResponse(BaseModel):
    id: int
    user_id: int
    category_id: int | None
    amount: Decimal
    description: str
    transaction_date: date
    type: str
    source: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TransactionListResponse(BaseModel):
    items: list[TransactionResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
