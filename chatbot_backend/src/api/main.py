import logging
import os
from typing import List

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette import status

from src.core.config import get_settings, Settings
from src.core.db import get_db
from src.routers import users, sessions, messages, audio, transcripts

# Initialize logger
logger = logging.getLogger("chatbot_backend")
logging.basicConfig(level=logging.INFO)


# PUBLIC_INTERFACE
def create_app() -> FastAPI:
    """
    This function creates and configures the FastAPI application instance.
    It sets up middleware, OpenAPI metadata, exception handlers, and registers routers.
    """
    settings = get_settings()

    app = FastAPI(
        title="Voice Chatbot Backend",
        description=(
            "FastAPI backend for real-time voice-based chatbot interactions. "
            "Provides REST APIs for user/session management, audio streaming endpoints, "
            "real-time transcription, and chat history storage. Integrates with Gemini Live "
            "and PostgreSQL as per chatbot_database schema."
        ),
        version="0.1.0",
        openapi_tags=[
            {"name": "health", "description": "Service health and info"},
            {"name": "users", "description": "User management"},
            {"name": "sessions", "description": "Chat sessions management"},
            {"name": "messages", "description": "Chat messages and history"},
            {"name": "transcripts", "description": "Transcription records"},
            {"name": "audio", "description": "Audio upload/streaming and VAD"},
        ],
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ALLOW_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handlers
    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled error: %s", exc)
        return JSONResponse(
            {"detail": "Internal Server Error"},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    # Health endpoint
    class HealthResponse(BaseModel):
        status: str = Field(..., description="Service status")
        db_connected: bool = Field(..., description="Database connectivity status")
        model: str = Field(..., description="Configured Gemini model")
        vad_enabled: bool = Field(..., description="Voice Activity Detection enabled flag")

    @app.get(
        "/",
        tags=["health"],
        summary="Health Check",
        description="Returns service status and basic configuration details.",
        response_model=HealthResponse,
    )
    async def health_check(
        settings: Settings = Depends(get_settings),
        db=Depends(get_db),
    ):
        try:
            # ping DB quickly
            await db.fetchval("SELECT 1;")
            db_ok = True
        except Exception as e:
            logger.error("DB health check failed: %s", e)
            db_ok = False

        return HealthResponse(
            status="healthy",
            db_connected=db_ok,
            model=settings.GEMINI_MODEL,
            vad_enabled=settings.VAD_ENABLED,
        )

    # Register routers
    app.include_router(users.router, prefix="/users", tags=["users"])
    app.include_router(sessions.router, prefix="/sessions", tags=["sessions"])
    app.include_router(messages.router, prefix="/messages", tags=["messages"])
    app.include_router(transcripts.router, prefix="/transcripts", tags=["transcripts"])
    app.include_router(audio.router, prefix="/audio", tags=["audio"])

    return app


# Create the ASGI app instance
app = create_app()
