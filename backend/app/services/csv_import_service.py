
import pandas as pd
from io import BytesIO
from decimal import Decimal
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.services.category_service import suggest_category


REQUIRED_COLUMNS = {
    "date": ["date", "transaction date", "txn date", "value date"],
    "description": [
        "description", "narration", "details",
        "merchant", "particulars"
    ],
    "amount": ["amount", "transaction amount"],
    "debit": ["debit", "withdrawal", "withdrawal amount", "dr"],
    "credit": ["credit", "deposit", "deposit amount", "cr"]
}


def normalize_column_name(column: str) -> str:
    return (
        str(column).strip().lower()
        .replace("_", " ")
        .replace("-", " ")
    )


def detect_columns(df: pd.DataFrame) -> dict:
    column_mapping = {}

    for standard_name, possible_names in REQUIRED_COLUMNS.items():
        for column in df.columns:
            normalized = normalize_column_name(column)

            if normalized in possible_names:
                column_mapping[standard_name] = column
                break

    required = {"date", "description"}

    if not required.issubset(column_mapping):
        missing = required - set(column_mapping)
        raise ValueError(
            f"CSV is missing required columns: {', '.join(sorted(missing))}"
        )

    has_amount = "amount" in column_mapping
    has_debit_credit = (
        "debit" in column_mapping and "credit" in column_mapping
    )

    if not has_amount and not has_debit_credit:
        raise ValueError(
            "CSV must contain an Amount column or both Debit and Credit columns"
        )

    if not has_amount and (
        "debit" in column_mapping or "credit" in column_mapping
    ) and not has_debit_credit:
        raise ValueError("CSV must contain both Debit and Credit columns")

    return column_mapping


def parse_csv_file(file_content: bytes) -> pd.DataFrame:
    try:
        df = pd.read_csv(BytesIO(file_content))
    except Exception as error:
        raise ValueError("Unable to read CSV file") from error

    if df.empty:
        raise ValueError("CSV file contains no transactions")

    df.columns = [str(column).strip() for column in df.columns]
    column_mapping = detect_columns(df)

    dates = pd.to_datetime(
        df[column_mapping["date"]],
        errors="coerce",
        dayfirst=True
    ).dt.date

    descriptions = (
        df[column_mapping["description"]]
        .astype("string")
        .str.strip()
    )

    if "amount" in column_mapping:
        amount_values = pd.to_numeric(
            df[column_mapping["amount"]]
            .astype("string")
            .str.replace(",", "", regex=False)
            .str.replace("₹", "", regex=False)
            .str.strip(),
            errors="coerce"
        )
    else:
        debit = pd.to_numeric(
            df[column_mapping["debit"]]
            .astype("string")
            .str.replace(",", "", regex=False)
            .str.replace("₹", "", regex=False)
            .str.strip(),
            errors="coerce"
        ).fillna(0)

        credit = pd.to_numeric(
            df[column_mapping["credit"]]
            .astype("string")
            .str.replace(",", "", regex=False)
            .str.replace("₹", "", regex=False)
            .str.strip(),
            errors="coerce"
        ).fillna(0)

        amount_values = credit - debit

    return pd.DataFrame({
        "transaction_date": dates,
        "description": descriptions,
        "amount": amount_values
    })


def validate_and_classify_rows(
    df: pd.DataFrame
) -> tuple[pd.DataFrame, list[dict]]:

    valid_rows = []
    errors = []

    for index, row in df.iterrows():
        csv_row_number = index + 2

        transaction_date = row["transaction_date"]
        description = row["description"]
        amount = row["amount"]

        if pd.isna(transaction_date):
            errors.append({
                "row": csv_row_number,
                "reason": "Invalid or missing transaction date"
            })
            continue

        if pd.isna(description) or not str(description).strip():
            errors.append({
                "row": csv_row_number,
                "reason": "Missing transaction description"
            })
            continue

        if pd.isna(amount) or amount == 0:
            errors.append({
                "row": csv_row_number,
                "reason": "Invalid, missing or zero transaction amount"
            })
            continue

        transaction_type = "income" if amount > 0 else "expense"

        valid_rows.append({
            "transaction_date": transaction_date,
            "description": str(description).strip(),
            "amount": abs(float(amount)),
            "type": transaction_type
        })

    return pd.DataFrame(valid_rows), errors


def import_csv_transactions(
    db: Session,
    user_id: int,
    file_content: bytes,
    filename: str
) -> dict:

    parsed_df = parse_csv_file(file_content)
    valid_df, errors = validate_and_classify_rows(parsed_df)

    duplicate_count = 0
    transactions_to_add = []
    seen_transactions = set()

    for _, row in valid_df.iterrows():
        amount = Decimal(str(row["amount"]))

        duplicate_key = (
            row["transaction_date"],
            str(row["description"]).strip().lower(),
            amount,
            row["type"]
        )

        if duplicate_key in seen_transactions:
            duplicate_count += 1
            continue

        seen_transactions.add(duplicate_key)

        existing_transaction = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == user_id,
                Transaction.transaction_date == row["transaction_date"],
                Transaction.description == row["description"],
                Transaction.amount == amount,
                Transaction.type == row["type"]
            )
            .first()
        )

        if existing_transaction:
            duplicate_count += 1
            continue

        # Suggest a category based on transaction description
        suggested_category = suggest_category(
            db=db,
            user_id=user_id,
            description=row["description"],
            transaction_type=row["type"]
        )

        # Add transaction with suggested category
        transactions_to_add.append(
            Transaction(
                user_id=user_id,
                amount=amount,
                description=row["description"],
                transaction_date=row["transaction_date"],
                type=row["type"],
                category_id=(
                    suggested_category.id
                    if suggested_category
                    else None
                ),
                source="csv"
            )
        )

    try:
        db.add_all(transactions_to_add)
        db.commit()
        imported_count = len(transactions_to_add)

    except Exception:
        db.rollback()
        raise

    return {
        "filename": filename,
        "total_rows": len(parsed_df),
        "imported_count": imported_count,
        "duplicate_count": duplicate_count,
        "rejected_count": len(errors),
        "errors": errors
    }
