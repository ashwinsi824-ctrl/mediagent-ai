"""
MediAgent AI — Error Response Schemas

Standardized error envelope used across all API error responses.
Every error returned by the API follows this exact structure,
making it predictable for frontend consumers.

Example response:
    {
        "error": {
            "code": "SESSION_NOT_FOUND",
            "message": "No session found with ID: abc-123",
            "status": 404
        }
    }
"""

from pydantic import BaseModel


class ErrorDetail(BaseModel):
    """Inner error object with machine-readable code and human-readable message."""

    code: str
    message: str
    status: int


class ErrorResponse(BaseModel):
    """Top-level error envelope. Every API error returns this shape."""

    error: ErrorDetail
