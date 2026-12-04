
from datetime import date
from decimal import Decimal
from app.models.savings_contribution import (
    SavingsContribution as SavingsContributionRecord
)
from sqlalchemy.orm import Session

from app.models.savings_goal import SavingsGoal
from app.schemas.savings_goal import (
    SavingsGoalCreate,
    SavingsGoalUpdate,
    SavingsContribution,
    SavingsContributionResponse,
)


def create_savings_goal(
    db: Session,
    user_id: int,
    goal_data: SavingsGoalCreate
):
    goal = SavingsGoal(
        user_id=user_id,
        name=goal_data.name,
        description=goal_data.description,
        target_amount=goal_data.target_amount,
        current_amount=Decimal("0.00"),
        target_date=goal_data.target_date,
        status="active"
    )

    try:
        db.add(goal)
        db.commit()
        db.refresh(goal)
        return goal
    except Exception:
        db.rollback()
        raise


def get_user_savings_goals(
    db: Session,
    user_id: int
):
    return (
        db.query(SavingsGoal)
        .filter(SavingsGoal.user_id == user_id)
        .order_by(SavingsGoal.created_at.desc())
        .all()
    )


def get_savings_goal_by_id(
    db: Session,
    user_id: int,
    goal_id: int
):
    return (
        db.query(SavingsGoal)
        .filter(
            SavingsGoal.id == goal_id,
            SavingsGoal.user_id == user_id
        )
        .first()
    )


def update_savings_goal(
    db: Session,
    user_id: int,
    goal_id: int,
    goal_data: SavingsGoalUpdate
):
    goal = get_savings_goal_by_id(db, user_id, goal_id)

    if goal is None:
        return None

    if goal.status != "active":
        raise ValueError("Only active goals can be updated")

    update_data = goal_data.model_dump(exclude_unset=True)

    new_target = update_data.get(
        "target_amount",
        goal.target_amount
    )

    if new_target < goal.current_amount:
        raise ValueError(
            "Target amount cannot be lower than current savings"
        )

    for field, value in update_data.items():
        setattr(goal, field, value)

    try:
        db.commit()
        db.refresh(goal)
        return goal
    except Exception:
        db.rollback()
        raise




def add_savings_contribution(
    db: Session,
    user_id: int,
    goal_id: int,
    contribution: SavingsContribution
):
    goal = get_savings_goal_by_id(db, user_id, goal_id)

    if goal is None:
        return None

    if goal.status != "active":
        raise ValueError(
            "Contributions can only be added to active goals"
        )

    new_amount = goal.current_amount + contribution.amount

    if new_amount > goal.target_amount:
        raise ValueError(
            "Contribution exceeds the remaining goal amount"
        )

    contribution_record = SavingsContributionRecord(
        goal_id=goal.id,
        amount=contribution.amount,
        note=contribution.note
    )

    goal.current_amount = new_amount

    if goal.current_amount == goal.target_amount:
        goal.status = "completed"

    try:
        db.add(contribution_record)
        db.commit()
        db.refresh(goal)
        return goal
    except Exception:
        db.rollback()
        raise


def delete_savings_goal(
    db: Session,
    user_id: int,
    goal_id: int
):
    goal = get_savings_goal_by_id(db, user_id, goal_id)

    if goal is None:
        return False

    try:
        db.delete(goal)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise


def get_savings_goal_progress(
    db: Session,
    user_id: int,
    goal_id: int
):
    goal = get_savings_goal_by_id(db, user_id, goal_id)

    if goal is None:
        return None

    remaining_amount = goal.target_amount - goal.current_amount

    progress_percentage = float(
        (goal.current_amount / goal.target_amount)
        * Decimal("100")
    )

    days_remaining = None

    if goal.target_date:
        days_remaining = (
            goal.target_date - date.today()
        ).days

    return {
        "goal_id": goal.id,
        "name": goal.name,
        "target_amount": goal.target_amount,
        "current_amount": goal.current_amount,
        "remaining_amount": remaining_amount,
        "progress_percentage": round(progress_percentage, 2),
        "target_date": goal.target_date,
        "days_remaining": days_remaining,
        "status": goal.status
    }

def get_savings_contribution_history(
    db: Session,
    user_id: int,
    goal_id: int
):
    goal = get_savings_goal_by_id(db, user_id, goal_id)

    if goal is None:
        raise ValueError("Savings goal not found")

    return (
        db.query(SavingsContributionRecord)
        .filter(SavingsContributionRecord.goal_id == goal_id)
        .order_by(SavingsContributionRecord.contributed_at.desc())
        .all()
    )