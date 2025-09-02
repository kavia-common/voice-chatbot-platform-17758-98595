from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# Users
class UserCreate(BaseModel):
    email: Optional[str] = Field(None, description="User email address")
    display_name: Optional[str] = Field(None, description="Display name")
    external_id: Optional[str] = Field(None, description="External auth ID")


class User(BaseModel):
    id: str
    email: Optional[str] = None
    display_name: Optional[str] = None
    external_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime


# Sessions
class SessionCreate(BaseModel):
    user_id: Optional[str] = Field(None, description="User ID (nullable for anonymous)")
    title: Optional[str] = Field(None, description="Optional session title")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Arbitrary metadata")


class Session(BaseModel):
    id: str
    user_id: Optional[str] = None
    title: Optional[str] = None
    status: str
    started_at: datetime
    ended_at: Optional[datetime] = None
    metadata: Dict[str, Any]
    created_at: datetime
    updated_at: datetime


# Messages
class MessageCreate(BaseModel):
    session_id: str = Field(..., description="Session ID")
    user_id: Optional[str] = Field(None, description="User ID if available")
    role: str = Field(..., description="Role: user|assistant|system")
    content: str = Field(..., description="Message content text")
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Message(BaseModel):
    id: str
    session_id: str
    user_id: Optional[str] = None
    role: str
    content: str
    metadata: Dict[str, Any]
    created_at: datetime
    deleted_at: Optional[datetime] = None


# Transcripts
class TranscriptCreate(BaseModel):
    session_id: str
    message_id: Optional[str] = None
    user_id: Optional[str] = None
    language: Optional[str] = None
    text: str
    confidence: Optional[float] = Field(None, ge=0, le=1)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Transcript(BaseModel):
    id: str
    session_id: str
    message_id: Optional[str] = None
    user_id: Optional[str] = None
    language: Optional[str] = None
    text: str
    confidence: Optional[float] = None
    metadata: Dict[str, Any]
    created_at: datetime


# Audio records
class AudioRecordCreate(BaseModel):
    session_id: str
    message_id: Optional[str] = None
    user_id: Optional[str] = None
    sample_rate_hz: int = 16000
    format: str = "pcm_s16le"
    channels: int = 1
    bit_depth: int = 16
    duration_ms: Optional[int] = None
    size_bytes: Optional[int] = None
    storage_uri: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AudioRecord(BaseModel):
    id: str
    session_id: str
    message_id: Optional[str] = None
    user_id: Optional[str] = None
    sample_rate_hz: int
    format: str
    channels: int
    bit_depth: int
    duration_ms: Optional[int] = None
    size_bytes: Optional[int] = None
    storage_uri: str
    metadata: Dict[str, Any]
    created_at: datetime
