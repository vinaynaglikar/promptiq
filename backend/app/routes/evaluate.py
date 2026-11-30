from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.evaluation import EvaluateRequest, EvaluateResponse
from app.services.evaluation_service import run_evaluation

router = APIRouter(prefix="/api", tags=["evaluation"])


@router.post("/evaluate", response_model=EvaluateResponse, status_code=status.HTTP_200_OK)
def evaluate_endpoint(request: EvaluateRequest, db: Session = Depends(get_db)):
    trimmed = request.prompt.strip()
    if not trimmed:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "code": "VALIDATION_ERROR",
                "message": "Please enter a prompt to evaluate.",
                "details": [{"field": "prompt", "issue": "empty"}]
            }
        )
    if len(trimmed) > 5000:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "code": "VALIDATION_ERROR",
                "message": "Prompt must be between 1 and 5000 characters.",
                "details": [{"field": "prompt", "issue": "too_long"}]
            }
        )

    # Use trimmed prompt
    request.prompt = trimmed
    return run_evaluation(request, db)
