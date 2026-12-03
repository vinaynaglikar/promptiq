from typing import Optional
from sqlalchemy.orm import Session
from app.models.evaluation import EvaluationModel
from app.schemas.evaluation import HistoryListResponse, HistoryItem, HistoryDeleteResponse


def list_history(db: Session, limit: int = 50, offset: int = 0) -> HistoryListResponse:
    """Lists evaluations sorted by created_at descending."""
    limit = min(max(1, limit), 200)
    offset = max(0, offset)

    total = db.query(EvaluationModel).count()
    records = (
        db.query(EvaluationModel)
        .order_by(EvaluationModel.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    items = [
        HistoryItem(
            id=r.id,
            category=r.category,
            target_model=getattr(r, "target_model", None) or "general",
            original_prompt=r.original_prompt,
            improved_prompt=r.improved_prompt,
            original_score=r.original_score,
            improved_score=r.improved_score,
            created_at=r.created_at,
        )
        for r in records
    ]

    return HistoryListResponse(total=total, items=items)


def delete_history_item(db: Session, eval_id: int) -> Optional[HistoryDeleteResponse]:
    """Deletes evaluation record by id. Returns None if record not found."""
    record = db.query(EvaluationModel).filter(EvaluationModel.id == eval_id).first()
    if not record:
        return None

    db.delete(record)
    db.commit()
    return HistoryDeleteResponse(deleted=True, id=eval_id)
