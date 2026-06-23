"""
MediAgent AI — FastAPI Application Entry Point

This is the main file that creates and configures the FastAPI application.
Run with: uvicorn app.main:app --reload

Responsibilities:
    1. Create the FastAPI app instance with metadata
    2. Configure CORS middleware for frontend access
    3. Set up database tables on startup (Base.metadata.create_all)
    4. Register the health check and root endpoints
    5. Handle application lifespan (startup/shutdown)
"""

import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import Base, engine, get_db
from app.core.exceptions import MediAgentError
from app.schemas import ErrorResponse, ErrorDetail
from app.api.assessments import router as assessments_router


# ── Logging Setup ────────────────────────────────────────────
# Configure logging so we can see what's happening during
# startup, requests, and shutdown.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("mediagent")


# ── Application Lifespan ─────────────────────────────────────
# FastAPI's lifespan context manager replaces the deprecated
# @app.on_event("startup") and @app.on_event("shutdown").

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs on application startup and shutdown.

    Startup:
        - Import all models so SQLAlchemy knows about them
        - Create all database tables if they don't exist
        - Log that the application is ready

    Shutdown:
        - Log that the application is shutting down
        - Engine disposal is handled automatically by SQLAlchemy
    """
    # ── STARTUP ──────────────────────────────────────────────
    settings = get_settings()

    # Import models to register them with SQLAlchemy's Base.
    # This import has a side effect: it tells Base about all the
    # table definitions so create_all() knows what to create.
    import app.models  # noqa: F401

    # Create all tables that don't exist yet.
    # This is safe to run multiple times — it won't drop existing data.
    Base.metadata.create_all(bind=engine)

    logger.info("=" * 60)
    logger.info("  MediAgent AI v%s", settings.APP_VERSION)
    logger.info("  Environment: %s", settings.ENVIRONMENT)
    logger.info("  Database: %s", settings.DATABASE_URL)
    logger.info("  Database tables created successfully")
    logger.info("=" * 60)

    yield  # ← Application runs here

    # ── SHUTDOWN ─────────────────────────────────────────────
    logger.info("MediAgent AI shutting down...")


# ── FastAPI App Instance ─────────────────────────────────────
settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Multi-agent healthcare guidance platform. "
        "Provides symptom triage, urgency classification, and health guidance. "
        "This system does NOT diagnose diseases or replace doctors."
    ),
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",       # Swagger UI
    redoc_url="/redoc",     # ReDoc alternative
    openapi_url="/openapi.json",
)


# ── CORS Middleware ──────────────────────────────────────────
# Required for the Next.js frontend to call this API.
# Without this, browser security blocks cross-origin requests.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],      # Allow all HTTP methods
    allow_headers=["*"],      # Allow all headers
)


# ── Exception Handlers ────────────────────────────────────────
@app.exception_handler(MediAgentError)
def mediagent_exception_handler(request: Request, exc: MediAgentError):
    """Catch custom business logic exceptions and format as ErrorResponse."""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=ErrorDetail(
                code=exc.code,
                message=exc.message,
                status=exc.status_code,
            )
        ).model_dump(),
    )


@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Catch Pydantic validation errors and format as ErrorResponse."""
    errors = exc.errors()
    msg = "Validation failed"
    if errors:
        loc = " -> ".join(str(x) for x in errors[0].get("loc", []))
        msg = f"Field {loc}: {errors[0].get('msg', 'invalid value')}"

    return JSONResponse(
        status_code=422,
        content=ErrorResponse(
            error=ErrorDetail(
                code="INVALID_INPUT",
                message=msg,
                status=422,
            )
        ).model_dump(),
    )


# ── Register Routers ─────────────────────────────────────────
app.include_router(assessments_router)


# ── Root Endpoint ────────────────────────────────────────────
@app.get(
    "/",
    tags=["Root"],
    summary="Application info",
    response_description="Basic application metadata and documentation link",
)
def root():
    """
    Returns basic application info.
    Use this to verify the API is running and find the docs URL.
    """
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": "Multi-agent healthcare guidance platform",
        "docs": "/docs",
        "health": "/api/v1/health",
    }


# ── Health Check Endpoint ────────────────────────────────────
@app.get(
    "/api/v1/health",
    tags=["Health"],
    summary="System health check",
    response_description="Health status of the API, database, and connected services",
)
def health_check(db: Session = Depends(get_db)):
    """
    Checks the health of all critical system components.

    Returns:
        - database: "connected" if a simple query succeeds
        - status: "healthy" if all components are operational

    This endpoint is used by:
        - Deployment platforms (Render, Railway) for health monitoring
        - Frontend to verify API availability
        - Developers to confirm everything is wired up
    """
    # ── Check Database Connectivity ──────────────────────────
    db_status = "disconnected"
    try:
        # Execute a trivial query to verify the DB connection works.
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        logger.error("Database health check failed: %s", str(e))
        db_status = f"error: {str(e)}"

    # ── Determine Overall Health ─────────────────────────────
    is_healthy = db_status == "connected"

    response = {
        "status": "healthy" if is_healthy else "unhealthy",
        "environment": settings.ENVIRONMENT,
        "database": db_status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    # Return 503 Service Unavailable if unhealthy.
    # Deployment platforms use this to detect failures.
    if not is_healthy:
        from fastapi.responses import JSONResponse
        return JSONResponse(content=response, status_code=503)

    return response
