from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from sqlalchemy.orm import Session
from app.config import settings
from app.models.user import UserModel
from app.schemas.auth import UserRegisterRequest, UserLoginRequest


def hash_password(password: str) -> str:
    pwd_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd_bytes, salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "iat": now})
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except jwt.PyJWTError:
        return None


def get_user_by_email(db: Session, email: str) -> UserModel | None:
    normalized_email = email.strip().lower()
    return db.query(UserModel).filter(UserModel.email == normalized_email).first()


def get_user_by_id(db: Session, user_id: int) -> UserModel | None:
    return db.query(UserModel).filter(UserModel.id == user_id).first()


def create_user(db: Session, req: UserRegisterRequest) -> UserModel:
    normalized_email = req.email.strip().lower()
    hashed = hash_password(req.password)
    user = UserModel(
        email=normalized_email,
        hashed_password=hashed,
        full_name=req.full_name.strip() if req.full_name else None
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, req: UserLoginRequest) -> UserModel | None:
    user = get_user_by_email(db, req.email)
    if not user:
        return None
    if not verify_password(req.password, user.hashed_password):
        return None
    return user
