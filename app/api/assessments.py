"""
MediAgent AI — Assessments Router

Provides endpoints for starting assessment sessions and sending messages.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import SessionStartResponse, MessageRequest, MessageResponse
from app.services.session_service import SessionService
from app.services.message_service import MessageService
from app.agents import EmergencySafetyAgent
from app.models import AssessmentModel
from app.core.disclaimer import (
    DISCLAIMER_SHORT,
    DISCLAIMER_FULL,
    GREETING_MESSAGE,
    ACKNOWLEDGE_MESSAGE,
)

router = APIRouter(prefix="/api/v1/assessments", tags=["Assessments"])


@router.post(
    "/start",
    response_model=SessionStartResponse,
    status_code=201,
    summary="Start a new symptom assessment session",
)
def start_assessment(db: Session = Depends(get_db)):
    """
    Start a new assessment session.
    Creates the session in the database and records the initial greeting message.
    """
    session = SessionService.create_session(db)

    # Save the initial assistant greeting message (turn 1)
    MessageService.save_message(
        db=db,
        session_id=session.id,
        role="assistant",
        content=GREETING_MESSAGE,
    )

    return SessionStartResponse(
        session_id=session.id,
        status=session.status,
        message=GREETING_MESSAGE,
        disclaimer=DISCLAIMER_SHORT,
    )


@router.post(
    "/{session_id}/message",
    response_model=MessageResponse,
    summary="Send a message to an active assessment session",
)
def send_message(
    session_id: str,
    request: MessageRequest,
    country: str = "US",
    db: Session = Depends(get_db),
):
    """
    Send a user message to an active assessment session.
    Validates that the session is active, saves the user message,
    runs the Emergency Safety Agent, and responds accordingly.
    """
    # 1. Validate session is active and not expired (raises appropriate exceptions)
    session = SessionService.get_active_session(db, session_id)

    # 2. Save user message (turn n)
    MessageService.save_message(
        db=db,
        session_id=session_id,
        role="user",
        content=request.message,
    )

    # 3. Run Emergency Safety Agent
    check_res = EmergencySafetyAgent.check(request.message, country=country)

    if check_res["is_emergency"]:
        # Mark session status = escalated in the database
        SessionService.escalate_session(db, session_id)

        # Save assistant emergency response message (turn n+1)
        assistant_msg = MessageService.save_message(
            db=db,
            session_id=session_id,
            role="assistant",
            content=check_res["message"],
        )

        # Create and store the final assessment record in the database
        assessment = AssessmentModel(
            session_id=session_id,
            symptoms={"reported_symptom": request.message},
            urgency_tier="emergency",
            confidence_score=1.0,
            red_flags=[check_res["rule_id"]] if check_res["rule_id"] else [],
            reasoning=check_res["message"],
            guidance={"action": "Seek immediate local emergency assistance"},
            disclaimer=DISCLAIMER_FULL,
        )
        db.add(assessment)
        db.commit()

        return MessageResponse(
            session_id=session_id,
            turn_number=assistant_msg.turn_number,
            type="emergency",
            message=check_res["message"],
            emergency_detected=True,
            red_flags=[check_res["rule_id"]] if check_res["rule_id"] else [],
            disclaimer=DISCLAIMER_SHORT,
        )

    # 4. Save assistant acknowledgment message (turn n+1)
    assistant_msg = MessageService.save_message(
        db=db,
        session_id=session_id,
        role="assistant",
        content=ACKNOWLEDGE_MESSAGE,
    )

    return MessageResponse(
        session_id=session_id,
        turn_number=assistant_msg.turn_number,
        type="acknowledge",
        message=ACKNOWLEDGE_MESSAGE,
        emergency_detected=False,
        red_flags=[],
        disclaimer=DISCLAIMER_SHORT,
    )
