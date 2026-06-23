"""
MediAgent AI — Session Service

Business logic for session lifecycle management.
All database operations for the 'sessions' table go through this service.

This is the ONLY place that reads/writes session data.
Route handlers call these methods — they never touch the DB directly.
"""

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.session import SessionModel
from app.core.exceptions import (
    SessionNotFoundError,
    SessionExpiredError,
    SessionNotActiveError,
)


class SessionService:
    """Handles all session CRUD operations and state management."""

    # ── Method 1: create_session ─────────────────────────────

    @staticmethod
    def create_session(db: Session) -> SessionModel:
        """
        Create a new assessment session with default state.

        Returns:
            The newly created SessionModel instance.

        Side effects:
            - Inserts a row into the 'sessions' table.
            - Commits the transaction.
        """
        session = SessionModel()  # defaults from model: status='active', session_state={}, expires_at=+30min
        db.add(session)
        db.commit()
        db.refresh(session)  # reload to get DB-generated defaults
        return session

    # ── Method 2: get_session ────────────────────────────────

    @staticmethod
    def get_session(db: Session, session_id: str) -> SessionModel:
        """
        Load a session by its ID.

        Args:
            db: Database session.
            session_id: UUID string of the session.

        Returns:
            The SessionModel instance.

        Raises:
            SessionNotFoundError: If no session exists with this ID.
        """
        session = db.query(SessionModel).filter(
            SessionModel.id == session_id
        ).first()

        if session is None:
            raise SessionNotFoundError(session_id)

        return session

    # ── Method 3: get_active_session ─────────────────────────

    @staticmethod
    def get_active_session(db: Session, session_id: str) -> SessionModel:
        """
        Load a session and verify it is active and not expired.

        This is the method used by the message endpoint — it ensures
        we only accept messages for valid, active sessions.

        Args:
            db: Database session.
            session_id: UUID string of the session.

        Returns:
            The SessionModel instance (guaranteed active + not expired).

        Raises:
            SessionNotFoundError: If session doesn't exist.
            SessionExpiredError: If session is past expires_at.
            SessionNotActiveError: If session status is not 'active'.
        """
        session = SessionService.get_session(db, session_id)

        # Check expiry first — an expired session should be marked abandoned.
        if session.expires_at and datetime.now(timezone.utc) > session.expires_at.replace(tzinfo=timezone.utc):
            session.status = "abandoned"
            db.commit()
            raise SessionExpiredError(session_id)

        # Check status — only 'active' sessions accept messages.
        if session.status != "active":
            raise SessionNotActiveError(session_id, session.status)

        return session

    # ── Method 4: escalate_session ───────────────────────────

    @staticmethod
    def escalate_session(db: Session, session_id: str) -> SessionModel:
        """
        Mark a session as escalated due to emergency detection.

        Called when the Emergency Safety Agent detects a critical condition.
        After escalation, no further messages are accepted.

        Args:
            db: Database session.
            session_id: UUID string of the session.

        Returns:
            The updated SessionModel with status='escalated'.
        """
        session = SessionService.get_session(db, session_id)
        session.status = "escalated"
        session.completed_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(session)
        return session

    # ── Method 5: update_session_state ───────────────────────

    @staticmethod
    def update_session_state(
        db: Session, session_id: str, updates: dict
    ) -> SessionModel:
        """
        Merge updates into the session's session_state JSON field.

        This is how agents persist their context between messages.
        The session_state column in SQLite stores all agent state
        (extracted symptoms, turn count, flags) — replacing Redis.

        Args:
            db: Database session.
            session_id: UUID string of the session.
            updates: Dict of key-value pairs to merge into session_state.

        Returns:
            The updated SessionModel with merged session_state.

        Example:
            update_session_state(db, "abc-123", {"turn_count": 2, "emergency_detected": True})
            # session_state becomes: {... existing keys ..., "turn_count": 2, "emergency_detected": True}
        """
        session = SessionService.get_session(db, session_id)

        # Merge updates into existing state.
        # We create a new dict to ensure SQLAlchemy detects the change
        # (SQLAlchemy won't detect in-place mutations of JSON columns).
        current_state = dict(session.session_state) if session.session_state else {}
        current_state.update(updates)
        session.session_state = current_state

        db.commit()
        db.refresh(session)
        return session
