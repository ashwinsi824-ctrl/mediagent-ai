"""
MediAgent AI — Custom Exceptions

Centralized exception classes mapped to HTTP status codes.
Raised by the service layer, caught by API route handlers,
and converted into standardized ErrorResponse JSON.
"""


class MediAgentError(Exception):
    """Base exception for all MediAgent AI errors."""

    def __init__(self, message: str, code: str, status_code: int = 500):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(self.message)


class SessionNotFoundError(MediAgentError):
    """Raised when a session ID does not exist in the database."""

    def __init__(self, session_id: str):
        super().__init__(
            message=f"No session found with ID: {session_id}",
            code="SESSION_NOT_FOUND",
            status_code=404,
        )


class SessionExpiredError(MediAgentError):
    """Raised when a session has passed its expires_at timestamp."""

    def __init__(self, session_id: str):
        super().__init__(
            message=f"Session {session_id} has expired. Please start a new assessment.",
            code="SESSION_EXPIRED",
            status_code=410,
        )


class SessionNotActiveError(MediAgentError):
    """Raised when trying to send a message to a non-active session."""

    def __init__(self, session_id: str, current_status: str):
        super().__init__(
            message=f"Session {session_id} is '{current_status}'. Only active sessions accept messages.",
            code="SESSION_NOT_ACTIVE",
            status_code=409,
        )
