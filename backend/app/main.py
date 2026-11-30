from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database.init_db import init_db
from app.routes.evaluate import router as evaluate_router
from app.routes.improve import router as improve_router
from app.routes.history import router as history_router
from app.routes.health import router as health_router
from app.routes.auth import router as auth_router

# Ensure tables are created on module load as well as lifespan
init_db()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="PromptIQ API",
    description="Deterministic AI Prompt Evaluation & Improvement Platform",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS setup: when allow_credentials=True, browsers reject wildcard '*'.
# We filter out '*' and use allow_origin_regex so the server echoes the requesting origin dynamically.
allowed_origins = [o for o in settings.cors_origin_list if o != "*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"^https?://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(evaluate_router)
app.include_router(improve_router)
app.include_router(history_router)
app.include_router(health_router)
app.include_router(auth_router)


@app.get("/")
def root():
    return {
        "status": "online",
        "service": "PromptIQ API",
        "docs": "/docs",
        "health": "/api/health"
    }


@app.head("/")
def root_head():
    return {}


# Unified error handlers per Appendix C
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    details = []
    message = "Request validation failed."
    for err in exc.errors():
        loc = err.get("loc", [])
        field_name = str(loc[-1]) if loc else "body"
        msg = err.get("msg", "")
        err_type = err.get("type", "")
        if "extra_forbidden" in err_type:
            issue = "unknown_field"
        elif "missing" in err_type:
            issue = "required"
        else:
            issue = err_type
        details.append({
            "field": field_name,
            "issue": issue
        })
        if field_name == "prompt" and "empty" in msg.lower():
            message = "Please enter a prompt to evaluate."
        elif field_name == "category":
            message = "Invalid category provided."

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": message,
                "details": details
            }
        }
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    if isinstance(exc.detail, dict) and "code" in exc.detail:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.detail}
        )

    code_map = {
        401: "UNAUTHORIZED",
        404: "NOT_FOUND",
        409: "CONFLICT",
        422: "VALIDATION_ERROR",
        503: "SERVICE_UNAVAILABLE",
    }
    code = code_map.get(exc.status_code, "INTERNAL_ERROR")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": code,
                "message": str(exc.detail) if exc.detail else "An error occurred."
            }
        }
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # Never leak stack traces
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected server error occurred. Please try again later."
            }
        }
    )
