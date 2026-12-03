from datetime import datetime, timezone
from sqlalchemy import Integer, String, Text, CheckConstraint, Index, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class EvaluationModel(Base):
    __tablename__ = "evaluations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id"), nullable=True)
    category: Mapped[str] = mapped_column(String, nullable=False)
    target_model: Mapped[str] = mapped_column(String, nullable=False, default="general", server_default="general")
    original_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    improved_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    original_score: Mapped[int] = mapped_column(Integer, nullable=False)
    improved_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[str] = mapped_column(
        String,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )

    __table_args__ = (
        CheckConstraint("original_score BETWEEN 0 AND 100", name="check_original_score_range"),
        CheckConstraint("improved_score IS NULL OR (improved_score BETWEEN 0 AND 100)", name="check_improved_score_range"),
        Index("idx_evaluations_created_at", "created_at"),
    )
