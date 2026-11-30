from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.evaluation import HistoryListResponse, HistoryDeleteResponse
from app.services.history_service import list_history, delete_history_item

router = APIRouter(prefix="/api", tags=["history"])


@router.get("/history", response_model=HistoryListResponse)
def get_history(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    return list_history(db, limit=limit, offset=offset)


@router.delete("/history/{id}", response_model=HistoryDeleteResponse)
def delete_history(id: int, db: Session = Depends(get_db)):
    result = delete_history_item(db, eval_id=id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "NOT_FOUND",
                "message": f"Evaluation record {id} not found.",
                "details": [{"field": "id", "issue": "not_found"}]
            }
        )
    return result
