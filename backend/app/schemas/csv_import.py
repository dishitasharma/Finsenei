
from pydantic import BaseModel, ConfigDict


class CSVImportError(BaseModel):
    row: int
    reason: str


class CSVImportResponse(BaseModel):
    filename: str
    total_rows: int
    imported_count: int
    duplicate_count: int
    rejected_count: int
    errors: list[CSVImportError]

    model_config = ConfigDict(from_attributes=True)
