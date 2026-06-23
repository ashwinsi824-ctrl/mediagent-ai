"""
MediAgent AI — Assessment Model

Represents the final triage result of an assessment session.
Created once per session when the Triage Agent completes classification.

Key design decisions:
    - One-to-one with sessions (UNIQUE constraint on session_id).
    - symptoms is a JSON column storing the structured data extracted by SIA.
    - guidance is a JSON column with { self_care_tips: [], warning_signs: [] }.
    - disclaimer is stored per-assessment so it's immutable after creation
      (even if we change the global disclaimer text later).
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _generate_uuid() -> str:
    """Generate a new UUID4 string for use as a primary key."""
    return str(uuid.uuid4())


class AssessmentModel(Base):
    """
    ORM model for the 'assessments' table.

    Contains the complete output of the triage pipeline:
        - What symptoms were identified (symptoms)
        - How urgent they are (urgency_tier + confidence_score)
        - Why (reasoning)
        - What to do about it (guidance)
        - Legal cover (disclaimer)
    """

    __tablename__ = "assessments"

    # ── Columns ──────────────────────────────────────────────
    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_generate_uuid
    )

    # One assessment per session — enforced by unique=True.
    session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    # Structured symptom data extracted by the Symptom Intake Agent.
    # Example: { "primary_symptom": "headache", "severity": 7, ... }
    symptoms: Mapped[dict] = mapped_column(JSON, nullable=False)

    # 4-tier urgency classification from the Triage Agent.
    # Valid values: "emergency", "urgent", "routine", "self_care"
    urgency_tier: Mapped[str] = mapped_column(String(20), nullable=False)

    # Model confidence in the classification (0.0 to 1.0).
    # Below 0.5 triggers a "see a doctor" override regardless of tier.
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)

    # Red-flag rule IDs that matched (e.g., ["RF-01", "RF-03"]).
    # Empty list for non-emergency assessments.
    red_flags: Mapped[list] = mapped_column(JSON, nullable=False, default=list)

    # Plain-language explanation of why this urgency tier was assigned.
    # Written by the Triage Agent LLM — 2-3 sentences.
    reasoning: Mapped[str] = mapped_column(Text, nullable=False)

    # Self-care tips and warning signs from the Triage Agent.
    # Example: { "self_care_tips": [...], "warning_signs": [...] }
    guidance: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    # Full medical disclaimer text — stored per-assessment for immutability.
    disclaimer: Mapped[str] = mapped_column(Text, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    # ── Relationships ────────────────────────────────────────
    session: Mapped["SessionModel"] = relationship(
        "SessionModel", back_populates="assessment"
    )

    def __repr__(self) -> str:
        return f"<Assessment {self.id[:8]}... tier={self.urgency_tier}>"
