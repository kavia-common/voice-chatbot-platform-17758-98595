import os
from functools import lru_cache
from typing import List

from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load .env if present
load_dotenv()


class Settings(BaseModel):
    """
    Centralized application configuration loaded from environment variables.
    Ensure these variables are set in the deployment environment.
    """
    ENV: str = Field(default=os.getenv("ENV", "development"), description="Environment name")
    DATABASE_URL: str = Field(
        default=os.getenv("DATABASE_URL", ""),
        description="PostgreSQL connection string (postgresql://USER:PASSWORD@HOST:PORT/DB)",
    )
    GEMINI_API_KEY: str = Field(default=os.getenv("GEMINI_API_KEY", ""), description="Gemini API key")
    GEMINI_MODEL: str = Field(default=os.getenv("GEMINI_MODEL", "gemini-live-2.5-flash-preview"), description="Gemini model name")
    VAD_ENABLED: bool = Field(default=(os.getenv("VAD_ENABLED", "true").lower() == "true"), description="Enable VAD (Voice Activity Detection)")
    VAD_SILENCE_MS: int = Field(default=int(os.getenv("VAD_SILENCE_MS", "600")), description="Silence threshold in ms to detect end of speech")
    VAD_ENERGY_THRESHOLD: float = Field(default=float(os.getenv("VAD_ENERGY_THRESHOLD", "0.01")), description="Energy threshold for VAD")
    CORS_ALLOW_ORIGINS: List[str] = Field(
        default_factory=lambda: os.getenv("CORS_ALLOW_ORIGINS", "*").split(","),
        description="Allowed origins for CORS",
    )
    AUDIO_SAMPLE_RATE: int = Field(default=int(os.getenv("AUDIO_SAMPLE_RATE", "16000")), description="Audio sample rate in Hz")
    AUDIO_BIT_DEPTH: int = Field(default=int(os.getenv("AUDIO_BIT_DEPTH", "16")), description="Audio bit depth")
    AUDIO_CHANNELS: int = Field(default=int(os.getenv("AUDIO_CHANNELS", "1")), description="Audio channels")

    class Config:
        arbitrary_types_allowed = True


# PUBLIC_INTERFACE
@lru_cache()
def get_settings() -> Settings:
    """Return singleton settings instance loaded from environment variables."""
    return Settings()
