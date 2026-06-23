"""
MediAgent AI — Message Schemas

Pydantic models for message-related API request and response bodies.
"""

from pydantic import BaseModel, Field


class MessageRequest(BaseModel):
    """
    Request body for sending a user message to an assessment session.

    Used by: POST /api/v1/assessments/{session_id}/message

    Validation:
        - message must be at least 1 character (no empty messages)
        - message must be at most 2000 characters (prevent abuse)
    """

    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="The user's symptom description or follow-up response",
        examples=["I have a headache and feel nauseous"],
    )


class MessageResponse(BaseModel):
    """
    Response returned after processing a user message.

    Contains the agent's reply, emergency detection result,
    and any matched red-flag rule IDs.
    """

    session_id: str
    turn_number: int
    type: str  # "emergency", "acknowledge", "follow_up", "assessment"
    message: str
    emergency_detected: bool
    red_flags: list[str]  # e.g., ["RF-01"] or []
    disclaimer: str
