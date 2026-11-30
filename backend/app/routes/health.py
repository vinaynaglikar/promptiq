from fastapi import APIRouter
from app.schemas.evaluation import HealthResponse, OllamaStatus
from app.services.ollama_client import check_ollama_availability
from app.config import settings

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    is_available = await check_ollama_availability()
    return HealthResponse(
        status="ok",
        version="1.0.0",
        ollama=OllamaStatus(
            available=is_available,
            model=settings.OLLAMA_MODEL
        )
    )
