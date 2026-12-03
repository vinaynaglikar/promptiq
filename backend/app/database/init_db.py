from sqlalchemy import text
from app.database.session import engine
from app.models.evaluation import Base
from app.models.user import UserModel  # noqa: F401


def init_db():
    Base.metadata.create_all(bind=engine)
    # Ensure user_id column exists in evaluations table if migrated
    with engine.begin() as conn:
        try:
            res = conn.execute(text("PRAGMA table_info(evaluations)")).fetchall()
            cols = [r[1] for r in res]
            if "user_id" not in cols:
                conn.execute(text("ALTER TABLE evaluations ADD COLUMN user_id INTEGER REFERENCES users(id)"))
            if "target_model" not in cols:
                conn.execute(text("ALTER TABLE evaluations ADD COLUMN target_model TEXT NOT NULL DEFAULT 'general'"))
        except Exception:
            pass
