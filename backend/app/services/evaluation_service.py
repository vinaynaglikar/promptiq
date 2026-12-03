from typing import Dict, Any
from sqlalchemy.orm import Session
from app.evaluation.scorer import evaluate_prompt
from app.models.evaluation import EvaluationModel
from app.schemas.evaluation import EvaluateResponse, EvaluateRequest


def run_evaluation(request: EvaluateRequest, db: Session) -> EvaluateResponse:
    """Evaluates prompt, saves to database history, returns EvaluateResponse."""
    target_model_str = request.target_model.value
    eval_result = evaluate_prompt(
        request.prompt,
        category=request.category.value,
        target_model=target_model_str,
    )

    # Save to SQLite database
    db_item = EvaluationModel(
        category=request.category.value,
        target_model=target_model_str,
        original_prompt=request.prompt,
        original_score=eval_result["overall_score"],
        improved_prompt=None,
        improved_score=None,
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)

    return EvaluateResponse(
        evaluation_id=db_item.id,
        category=request.category.value,
        target_model=target_model_str,
        overall_score=eval_result["overall_score"],
        label=eval_result["label"],
        scores=eval_result["scores"],
        strengths=eval_result["strengths"],
        weaknesses=eval_result["weaknesses"],
        suggestions=eval_result["suggestions"],
        conflicts=eval_result["conflicts"],
        notices=eval_result["notices"],
        disclaimer=eval_result["disclaimer"],
    )
