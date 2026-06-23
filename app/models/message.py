"""
MediAgent AI — Message Model

Represents a single conversation turn in an assessment session.
Messages are created for both user inputs and assistant responses.

Key design decisions:
    - turn_number is sequential per session — enables ordered replay.
    - role distinguishes user messages from agent responses.
    - metadata_ stores extracted entities, agent name, and processing info
      (trailing underscore avoids clash with Python's built-in 'metadata').
    - UniqueConstraint on (session_id, turn_number) prevents duplicate turns.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _generate_uuid() -> str:
    """Generate a new UUID4 string for use as a primary key."""
    return str(uuid.uuid4())


class MessageModel(Base):
    """
    ORM model for the 'messages' table.

    Each row is one turn in the conversation:
        - role="user"      → what the patient typed
        - role="assistant"  → what MediAgent AI responded
        - role="system"     → system messages (e.g., disclaimers, errors)
    """

    __tablename__ = "messages"

    # ── Table-Level Constraints ──────────────────────────────
    __table_args__ = (
        UniqueConstraint("session_id", "turn_number", name="uq_session_turn"),
    )

    # ── Columns ──────────────────────────────────────────────
    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_generate_uuid
    )

    session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
    )

    # Sequential turn number within the session (1, 2, 3, ...).
    # User message = odd turns, assistant response = even turns (by convention).
    turn_number: Mapped[int] = mapped_column(Integer, nullable=False)

    # Who sent this message: "user", "assistant", or "system".
    role: Mapped[str] = mapped_column(String(20), nullable=False)

    # The actual message text.
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # Optional JSON metadata — stores extracted entities, agent name,
    # processing time, etc. Named metadata_ to avoid Python keyword clash.
    metadata_: Mapped[dict | None] = mapped_column(
        "metadata", JSON, nullable=True, default=None
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    # ── Relationships ────────────────────────────────────────
    session: Mapped["SessionModel"] = relationship(
        "SessionModel", back_populates="messages"
    )

    def __repr__(self) -> str:
        return f"<Message turn={self.turn_number} role={self.role}>"
