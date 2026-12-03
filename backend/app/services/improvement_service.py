import re
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.models.evaluation import EvaluationModel
from app.schemas.evaluation import ImproveRequest, ImproveResponse
from app.evaluation.scorer import evaluate_prompt
from app.evaluation.diff import compute_diff
from app.improvement.rule_based import (
    improve_prompt_rule_based,
    extract_placeholders,
    build_placeholder_guides,
)
from app.improvement.ai_prompt import build_ollama_system_prompt
from app.improvement.validator import validate_ai_output
from app.services.ollama_client import check_ollama_availability, call_ollama_chat
from app.config import settings

IMPROVEMENT_DISCLAIMER = (
    "A higher score means the prompt is more clearly structured, not that it is guaranteed "
    "to produce a better response. Test the improved prompt with your AI tool to see the real difference."
)


async def run_improvement(request: ImproveRequest, db: Session) -> ImproveResponse:
    """
    Improves prompt via rule engine or optional local AI (Ollama).
    Updates or creates database history record.
    """
    category_str = request.category.value
    target_model_str = request.target_model.value
    original_eval = evaluate_prompt(
        request.prompt,
        category=category_str,
        target_model=target_model_str,
    )

    mode_requested = request.mode.value
    mode_used = "rule"
    model_name = None
    fallback_reason = None
    improved_text = None
    changes: List[Dict[str, str]] = []

    # Attempt AI mode if requested
    if mode_requested == "ai":
        is_available = await check_ollama_availability()
        if not is_available:
            fallback_reason = "ollama_unreachable"
        else:
            system_prompt = build_ollama_system_prompt(target_model_str)
            ai_text, error_code = await call_ollama_chat(request.prompt, system_prompt)
            if error_code:
                fallback_reason = error_code
            elif ai_text:
                is_valid, validation_error = validate_ai_output(request.prompt, ai_text)
                if is_valid:
                    improved_text = ai_text
                    mode_used = "ai"
                    model_name = settings.OLLAMA_MODEL
                    # Build changes list by comparing section presence
                    changes = [
                        {"type": "ai_rewrite", "description": f"Restructured and expanded using local AI ({model_name})."},
                        {"type": "clarity_structure", "description": "Clarified instructions and structured sections for AI interpretation."}
                    ]
                else:
                    fallback_reason = validation_error

    # Fall back to or execute rule-based mode
    if improved_text is None:
        rule_result = improve_prompt_rule_based(
            request.prompt,
            category=category_str,
            orig_eval=original_eval,
            target_model=target_model_str,
        )
        improved_text = rule_result["improved_prompt"]
        changes = rule_result["changes"]
        mode_used = "rule"

    placeholders = extract_placeholders(improved_text)
    placeholder_guides = (
        rule_result["placeholder_guides"]
        if mode_used == "rule"
        else build_placeholder_guides(placeholders)
    )

    # Re-evaluate improved prompt: strip placeholders before scoring
    clean_for_scoring = re.sub(r"\[[A-Z0-9_]+\]", "", improved_text)
    improved_eval = evaluate_prompt(
        clean_for_scoring,
        category=category_str,
        target_model=target_model_str,
    )

    diff_segments = compute_diff(request.prompt, improved_text)

    # Database handling: update if evaluation_id given, else create new
    eval_id = request.evaluation_id
    if eval_id:
        db_item = db.query(EvaluationModel).filter(EvaluationModel.id == eval_id).first()
        if db_item:
            db_item.target_model = target_model_str
            db_item.improved_prompt = improved_text
            db_item.improved_score = improved_eval["overall_score"]
            db.commit()
            db.refresh(db_item)
        else:
            # Create if ID not found
            db_item = EvaluationModel(
                category=category_str,
                target_model=target_model_str,
                original_prompt=request.prompt,
                original_score=original_eval["overall_score"],
                improved_prompt=improved_text,
                improved_score=improved_eval["overall_score"],
            )
            db.add(db_item)
            db.commit()
            db.refresh(db_item)
            eval_id = db_item.id
    else:
        db_item = EvaluationModel(
            category=category_str,
            target_model=target_model_str,
            original_prompt=request.prompt,
            original_score=original_eval["overall_score"],
            improved_prompt=improved_text,
            improved_score=improved_eval["overall_score"],
        )
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        eval_id = db_item.id

    return ImproveResponse(
        evaluation_id=eval_id,
        target_model=target_model_str,
        detected_intent=original_eval.get("detected_intent", category_str),
        mode_requested=mode_requested,
        mode_used=mode_used,
        model=model_name,
        fallback_reason=fallback_reason,
        original_prompt=request.prompt,
        improved_prompt=improved_text,
        changes=changes,
        placeholders=placeholders,
        placeholder_guides=placeholder_guides,
        clarification=original_eval.get("clarification"),
        diff=diff_segments,
        original_evaluation=original_eval,
        improved_evaluation=improved_eval,
        disclaimer=IMPROVEMENT_DISCLAIMER,
    )
