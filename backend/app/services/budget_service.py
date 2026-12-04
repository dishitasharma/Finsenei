
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.budget import Budget
from app.models.category import Category
from app.models.transaction import Transaction
from app.schemas.budget import BudgetCreate, BudgetUpdate


def validate_budget_category(
    db: Session,
    user_id: int,
    category_id: int
):
    category = (
        db.query(Category)
        .filter(
            Category.id == category_id,
            Category.type == "expense",
            (
                (Category.user_id == user_id)
                | (Category.user_id.is_(None))
            )
        )
        .first()
    )

    if category is None:
        raise ValueError(
            "Invalid category. Budgets can only be created "
            "for your own expense categories or default "
            "expense categories."
        )

    return category


def validate_budget_period(
    period_start: date,
    period_end: date
):
    if period_start > period_end:
        raise ValueError(
            "Budget end date cannot be earlier than start date"
        )


def create_budget(
    db: Session,
    user_id: int,
    budget_data: BudgetCreate
):
    validate_budget_period(
        budget_data.period_start,
        budget_data.period_end
    )

    validate_budget_category(
        db,
        user_id,
        budget_data.category_id
    )

    existing_budget = (
        db.query(Budget)
        .filter(
            Budget.user_id == user_id,
            Budget.category_id == budget_data.category_id,
            Budget.period_start == budget_data.period_start,
            Budget.period_end == budget_data.period_end
        )
        .first()
    )

    if existing_budget:
        raise ValueError(
            "A budget already exists for this category and period"
        )

    budget = Budget(
        user_id=user_id,
        category_id=budget_data.category_id,
        amount=budget_data.amount,
        period_start=budget_data.period_start,
        period_end=budget_data.period_end
    )

    try:
        db.add(budget)
        db.commit()
        db.refresh(budget)
        return budget
    except Exception:
        db.rollback()
        raise


def get_user_budgets(
    db: Session,
    user_id: int
):
    return (
        db.query(Budget)
        .filter(Budget.user_id == user_id)
        .order_by(Budget.period_start.desc())
        .all()
    )


def get_budget_by_id(
    db: Session,
    user_id: int,
    budget_id: int
):
    return (
        db.query(Budget)
        .filter(
            Budget.id == budget_id,
            Budget.user_id == user_id
        )
        .first()
    )


def update_budget(
    db: Session,
    user_id: int,
    budget_id: int,
    budget_data: BudgetUpdate
):
    budget = get_budget_by_id(db, user_id, budget_id)

    if budget is None:
        return None

    update_data = budget_data.model_dump(exclude_unset=True)

    new_start = update_data.get(
        "period_start",
        budget.period_start
    )

    new_end = update_data.get(
        "period_end",
        budget.period_end
    )

    validate_budget_period(new_start, new_end)

    existing_budget = (
        db.query(Budget)
        .filter(
            Budget.user_id == user_id,
            Budget.category_id == budget.category_id,
            Budget.period_start == new_start,
            Budget.period_end == new_end,
            Budget.id != budget_id
        )
        .first()
    )

    if existing_budget:
        raise ValueError(
            "A budget already exists for this category and period"
        )

    for field, value in update_data.items():
        setattr(budget, field, value)

    try:
        db.commit()
        db.refresh(budget)
        return budget
    except Exception:
        db.rollback()
        raise


def delete_budget(
    db: Session,
    user_id: int,
    budget_id: int
):
    budget = get_budget_by_id(db, user_id, budget_id)

    if budget is None:
        return False

    try:
        db.delete(budget)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise


def get_budget_progress(
    db: Session,
    user_id: int,
    budget_id: int
):
    budget = get_budget_by_id(db, user_id, budget_id)

    if budget is None:
        return None

    category = (
        db.query(Category)
        .filter(Category.id == budget.category_id)
        .first()
    )

    expenses = (
        db.query(Transaction.amount)
        .filter(
            Transaction.user_id == user_id,
            Transaction.category_id == budget.category_id,
            Transaction.type == "expense",
            Transaction.transaction_date >= budget.period_start,
            Transaction.transaction_date <= budget.period_end
        )
        .all()
    )

    total_spent = sum(
        (row[0] for row in expenses),
        Decimal("0.00")
    )

    remaining = budget.amount - total_spent

    usage_percentage = float(
        (total_spent / budget.amount) * Decimal("100")
    )

    if total_spent > budget.amount:
        budget_status = "exceeded"
    elif usage_percentage >= 90:
        budget_status = "critical"
    elif usage_percentage >= 80:
        budget_status = "warning"
    else:
        budget_status = "healthy"

    return {
        "budget_id": budget.id,
        "category_id": budget.category_id,
        "category_name": category.name if category else "Unknown",
        "budget_amount": budget.amount,
        "spent_amount": total_spent,
        "remaining_amount": remaining,
        "usage_percentage": round(usage_percentage, 2),
        "status": budget_status,
        "period_start": budget.period_start,
        "period_end": budget.period_end
    }


def format_budget_summary(budgets: list[dict]) -> str:
    """Format verified budget data without an LLM call."""

    if not budgets:
        return "You haven't created any budgets yet."

    lines = ["Here's an overview of your budgets:\n"]

    for budget in budgets:
        category = budget.get("category_name", "Unknown")
        amount = float(budget.get("budget_amount", 0))
        spent = float(budget.get("spent_amount", 0))
        remaining = float(budget.get("remaining_amount", 0))
        usage = float(budget.get("usage_percentage", 0))
        status = budget.get("status", "unknown").capitalize()

        lines.append(
            f"**{category}**\n"
            f"- Budget: ₹{amount:,.2f}\n"
            f"- Spent: ₹{spent:,.2f}\n"
            f"- Remaining: ₹{remaining:,.2f}\n"
            f"- Budget used: {usage:.2f}%\n"
            f"- Status: {status}\n"
        )

    lines.append(
        "\nThese figures are based on your recorded budgets and expenses."
    )

    return "\n".join(lines)
