import time
import httpx
from typing import Tuple, Optional
from app.config import settings

_availability_cache: Optional[Tuple[bool, float]] = None
CACHE_TTL_SECONDS = 10.0


async def check_ollama_availability() -> bool:
    """
    Checks if Ollama is running and has the configured model available.
    Caches the result for 10 seconds per Appendix D.2.
    """
    global _availability_cache
    now = time.time()
    if _availability_cache is not None:
        cached_result, timestamp = _availability_cache
        if now - timestamp < CACHE_TTL_SECONDS:
            return cached_result

    url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/tags"
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                data = resp.json()
                models = [m.get("name", "") for m in data.get("models", [])]
                # Check if configured model is in tags
                target = settings.OLLAMA_MODEL.lower()
                is_available = any(target in m.lower() for m in models)
                _availability_cache = (is_available, now)
                return is_available
    except Exception:
        pass

    _availability_cache = (False, now)
    return False


async def call_ollama_chat(prompt: str, system_prompt: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Calls Ollama chat endpoint with streaming disabled and temperature 0.3.
    Returns (response_text, error_reason).
    """
    url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/chat"
    payload = {
        "model": settings.OLLAMA_MODEL,
        "stream": False,
        "options": {
            "temperature": 0.3
        },
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
    }

    try:
        async with httpx.AsyncClient(timeout=float(settings.OLLAMA_TIMEOUT_SECONDS)) as client:
            resp = await client.post(url, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                content = data.get("message", {}).get("content", "").strip()
                if content:
                    return content, None
                return None, "output_empty"
            return None, f"http_{resp.status_code}"
    except httpx.TimeoutException:
        return None, "timeout"
    except httpx.ConnectError:
        return None, "ollama_unreachable"
    except Exception as e:
        return None, "ollama_error"
