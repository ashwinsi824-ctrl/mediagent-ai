"""
MediAgent AI — Session Model

Represents an assessment session in the database.
Each session tracks one complete symptom assessment conversation.

Key design decisions:
    - UUID string IDs (not auto-increment) for security — no sequential guessing.
    - session_state is a JSON column that replaces Redis — stores all agent
      context (extracted symptoms, turn count, flags) directly in PostgreSQL/SQLite.
    - expires_at enables automatic session expiry without a background job.
"""

import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import JSON, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _generate_uuid() -> str:
    """Generate a new UUID4 string for use as a primary key."""
    return str(uuid.uuid4())


def _default_expiry() -> datetime:
    """Session expires 30 minutes from creation."""
    return datetime.now(timezone.utc) + timedelta(minutes=30)


def _default_session_state() -> dict:
    """
    Initial session state — this is what gets stored in the JSON column
    and updated as agents process messages. Replaces Redis entirely.
    """
    return {
        "turn_count": 0,
        "extracted_symptoms": {},
        "missing_fields": [],
        "assessment_ready": False,
        "emergency_detected": False,
        "last_agent": None,
    }


class SessionModel(Base):
    """
    ORM model for the 'sessions' table.

    Lifecycle:
        active → completed   (normal assessment flow)
        active → escalated   (emergency detected)
        active → abandoned   (session expired without completion)
    """

    __tablename__ = "sessions"

    # ── Columns ──────────────────────────────────────────────
    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_generate_uuid
    )

    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="active"
    )

    # JSON column storing all agent context — replaces Redis.
    # Updated after every message by the Orchestrator.
    session_state: Mapped[dict] = mapped_column(
        JSON, nullable=False, default=_default_session_state
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_default_expiry
    )

    # ── Relationships ────────────────────────────────────────
    # One session has many messages.
    # cascade="all, delete-orphan" ensures messages are deleted
    # when the session is deleted.
    messages: Mapped[list["MessageModel"]] = relationship(
        "MessageModel",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="MessageModel.turn_number",
    )

    # One session has at most one assessment (created at the end).
    assessment: Mapped["AssessmentModel | None"] = relationship(
        "AssessmentModel",
        back_populates="session",
        uselist=False,
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Session {self.id[:8]}... status={self.status}>"
