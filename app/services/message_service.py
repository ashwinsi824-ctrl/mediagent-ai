"""
MediAgent AI — Message Service

Business logic for message persistence and conversation history.
"""

from sqlalchemy.orm import Session
from app.models.message import MessageModel
from app.services.session_service import SessionService


class MessageService:
    """Handles all message CRUD operations and turn calculations."""

    @staticmethod
    def save_message(
        db: Session,
        session_id: str,
        role: str,
        content: str,
        metadata: dict | None = None,
    ) -> MessageModel:
        """
        Save a new message to the database, auto-calculating the next turn_number.

        Args:
            db: Database session.
            session_id: UUID string of the session.
            role: "user", "assistant", or "system".
            content: The text content of the message.
            metadata: Optional additional metadata dict.

        Returns:
            The saved MessageModel instance.
        """
        # Validate that the session exists
        SessionService.get_session(db, session_id)

        # Retrieve the last message to calculate the next turn number
        last_message = (
            db.query(MessageModel)
            .filter(MessageModel.session_id == session_id)
            .order_by(MessageModel.turn_number.desc())
            .first()
        )
        next_turn = (last_message.turn_number + 1) if last_message else 1

        message = MessageModel(
            session_id=session_id,
            turn_number=next_turn,
            role=role,
            content=content,
            metadata_=metadata,
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message

    # ── Method 2: get_conversation ───────────────────────────

    @staticmethod
    def get_conversation(db: Session, session_id: str) -> list[MessageModel]:
        """
        Retrieve all messages in a session, ordered by turn_number.

        Args:
            db: Database session.
            session_id: UUID string of the session.

        Returns:
            A list of MessageModel instances ordered by turn_number.
        """
        # Validate that the session exists
        SessionService.get_session(db, session_id)

        return (
            db.query(MessageModel)
            .filter(MessageModel.session_id == session_id)
            .order_by(MessageModel.turn_number.asc())
            .all()
        )

    # ── Method 3: get_turn_count ─────────────────────────────

    @staticmethod
    def get_turn_count(db: Session, session_id: str) -> int:
        """
        Get the total number of messages in a session.

        Args:
            db: Database session.
            session_id: UUID string of the session.

        Returns:
            The number of messages in the session.
        """
        # Validate that the session exists
        SessionService.get_session(db, session_id)

        return (
            db.query(MessageModel)
            .filter(MessageModel.session_id == session_id)
            .count()
        )


