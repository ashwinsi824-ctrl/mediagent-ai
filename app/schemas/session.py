"""
MediAgent AI — Session Schemas

Pydantic models for session-related API responses.
"""

from pydantic import BaseModel


class SessionStartResponse(BaseModel):
    """
    Response returned when a new assessment session is started.

    Returned by: POST /api/v1/assessments/start
    """

    session_id: str
    status: str
    message: str
    disclaimer: str
