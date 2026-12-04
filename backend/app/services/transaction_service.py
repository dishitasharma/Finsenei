from datetime import date
from sqlalchemy.orm import Session
from app.models.category import Category
from app.models.transaction import Transaction
from app.schemas.transaction import TransactionCreate, TransactionUpdate

def validate_transaction_category(
    db: Session,
    user_id: int,
    category_id: int | None,
    transaction_type: str
) -> None:
    if category_id is None:
        return

    category = (
        db.query(Category)
        .filter(
            Category.id == category_id,
            (Category.user_id.is_(None)) |
            (Category.user_id == user_id)
        )
        .first()
    )

    if category is None:
        raise ValueError("Invalid category or category does not belong to you")

    if category.type != transaction_type:
        raise ValueError(
            "Category type must match transaction type"
        )

def create_transaction(
    db: Session,
    user_id: int,
    transaction_data: TransactionCreate
) -> Transaction:

    # Validate category before creating transaction
    validate_transaction_category(
        db,
        user_id,
        transaction_data.category_id,
        transaction_data.type
    )

    transaction = Transaction(
        user_id=user_id,
        amount=transaction_data.amount,
        description=transaction_data.description,
        transaction_date=transaction_data.transaction_date,
        type=transaction_data.type,
        category_id=transaction_data.category_id,
        source="manual"
    )

    db.add(transaction)
    db.commit()
    db.refresh(transaction)

    return transaction

def get_user_transactions(
    db: Session,
    user_id: int,
    transaction_type: str | None = None,
    category_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    search: str | None = None,
    page: int = 1,
    page_size: int = 10,
    sort_order: str = "desc"
) -> tuple[list[Transaction], int]:

    query = db.query(Transaction).filter(
        Transaction.user_id == user_id
    )

    # Filter by income or expense
    if transaction_type:
        query = query.filter(
            Transaction.type == transaction_type
        )

    # Filter by category
    if category_id is not None:
        query = query.filter(
            Transaction.category_id == category_id
        )

    # Filter by date range
    if start_date:
        query = query.filter(
            Transaction.transaction_date >= start_date
        )

    if end_date:
        query = query.filter(
            Transaction.transaction_date <= end_date
        )

    # Search transaction descriptions
    if search and search.strip():
        query = query.filter(
            Transaction.description.ilike(
                f"%{search.strip()}%"
            )
        )

    # Count matching transactions before pagination
    total = query.count()

    # Sort transactions
    if sort_order == "asc":
        query = query.order_by(
            Transaction.transaction_date.asc(),
            Transaction.id.asc()
        )
    else:
        query = query.order_by(
            Transaction.transaction_date.desc(),
            Transaction.id.desc()
        )

    # Apply pagination
    transactions = (
        query
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return transactions, total


def get_transaction_by_id(
    db: Session,
    user_id: int,
    transaction_id: int
) -> Transaction | None:
    return (
        db.query(Transaction)
        .filter(
            Transaction.id == transaction_id,
            Transaction.user_id == user_id
        )
        .first()
    )


def update_transaction(
    db: Session,
    transaction: Transaction,
    transaction_data: TransactionUpdate
) -> Transaction:

    update_data = transaction_data.model_dump(exclude_unset=True)

    new_type = update_data.get("type", transaction.type)
    new_category_id = update_data.get(
        "category_id",
        transaction.category_id
    )

    validate_transaction_category(
        db,
        transaction.user_id,
        new_category_id,
        new_type
    )

    for field, value in update_data.items():
        setattr(transaction, field, value)

    db.commit()
    db.refresh(transaction)

    return transaction


def delete_transaction(
    db: Session,
    transaction: Transaction
) -> None:
    db.delete(transaction)
    db.commit()
