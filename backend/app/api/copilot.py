
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.user import User
from app.schemas.copilot import (
    CopilotRequest,
    CopilotResponse,
)
from app.services.agent_service import run_finance_agent
from app.services.ollama_service import OllamaError


router = APIRouter(
    prefix="/copilot",
    tags=["AI Copilot"]
)


@router.post("/chat", response_model=CopilotResponse)
def copilot_chat(
    request: CopilotRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = run_finance_agent(
            db=db,
            user_id=current_user.id,
            message=request.message,
            history=request.history
        )

        return result

    except OllamaError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error)
        )
