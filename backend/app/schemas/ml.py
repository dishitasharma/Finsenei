
from pydantic import BaseModel, Field


class TransactionClassificationRequest(BaseModel):
    description: str = Field(
        min_length=1,
        max_length=500
    )


class BatchClassificationRequest(BaseModel):
    descriptions: list[str] = Field(
        min_length=1,
        max_length=100
    )


class TransactionClassificationResponse(BaseModel):
    description: str
    predicted_category: str
    suggested_category: str
    confidence: float
    confidence_percentage: float
    needs_review: bool


class BatchClassificationResponse(BaseModel):
    total: int
    needs_review_count: int
    predictions: list[TransactionClassificationResponse]
