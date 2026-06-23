"""
MediAgent AI — Schemas Package

Re-exports all Pydantic request/response models for convenient imports.

Usage:
    from app.schemas import MessageRequest, MessageResponse, SessionStartResponse
"""

from app.schemas.error import ErrorDetail, ErrorResponse
from app.schemas.session import SessionStartResponse
from app.schemas.message import MessageRequest, MessageResponse

__all__ = [
    "ErrorDetail",
    "ErrorResponse",
    "SessionStartResponse",
    "MessageRequest",
    "MessageResponse",
]
