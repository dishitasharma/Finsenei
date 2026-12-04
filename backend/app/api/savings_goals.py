
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.user import User
from app.schemas.savings_goal import (
    SavingsGoalCreate,
    SavingsGoalUpdate,
    SavingsContribution,
    SavingsGoalResponse,
    SavingsGoalProgressResponse,
    SavingsContributionResponse,
)
from app.services.savings_goal_service import (
    create_savings_goal,
    get_user_savings_goals,
    get_savings_goal_by_id,
    update_savings_goal,
    add_savings_contribution,
    delete_savings_goal,
    get_savings_goal_progress,
    get_savings_contribution_history,
)

router = APIRouter(
    prefix="/savings-goals",
    tags=["Savings Goals"]
)


@router.post(
    "/",
    response_model=SavingsGoalResponse,
    status_code=status.HTTP_201_CREATED
)
def create_goal(
    goal_data: SavingsGoalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return create_savings_goal(
        db=db,
        user_id=current_user.id,
        goal_data=goal_data
    )


@router.get("/", response_model=list[SavingsGoalResponse])
def list_goals(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_user_savings_goals(
        db=db,
        user_id=current_user.id
    )


@router.get("/{goal_id}", response_model=SavingsGoalResponse)
def retrieve_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    goal = get_savings_goal_by_id(
        db=db,
        user_id=current_user.id,
        goal_id=goal_id
    )

    if goal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Savings goal not found"
        )

    return goal


@router.patch("/{goal_id}", response_model=SavingsGoalResponse)
def modify_goal(
    goal_id: int,
    goal_data: SavingsGoalUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        goal = update_savings_goal(
            db=db,
            user_id=current_user.id,
            goal_id=goal_id,
            goal_data=goal_data
        )

        if goal is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Savings goal not found"
            )

        return goal

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.post(
    "/{goal_id}/contribute",
    response_model=SavingsGoalResponse
)
def contribute_to_goal(
    goal_id: int,
    contribution: SavingsContribution,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        goal = add_savings_contribution(
            db=db,
            user_id=current_user.id,
            goal_id=goal_id,
            contribution=contribution
        )

        if goal is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Savings goal not found"
            )

        return goal

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.get(
    "/{goal_id}/progress",
    response_model=SavingsGoalProgressResponse
)
def retrieve_goal_progress(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    progress = get_savings_goal_progress(
        db=db,
        user_id=current_user.id,
        goal_id=goal_id
    )

    if progress is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Savings goal not found"
        )

    return progress


@router.delete(
    "/{goal_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    deleted = delete_savings_goal(
        db=db,
        user_id=current_user.id,
        goal_id=goal_id
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Savings goal not found"
        )

@router.get(
    "/{goal_id}/contributions",
    response_model=list[SavingsContributionResponse]
)
def get_contribution_history(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return get_savings_contribution_history(
            db=db,
            user_id=current_user.id,
            goal_id=goal_id
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )