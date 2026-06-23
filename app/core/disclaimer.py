"""
MediAgent AI — Disclaimer and Message Constants

Centralized text constants for disclaimers, greetings, and
standard messages used across the application.

These are stored here (not in the database or config) because
they are static text that should be version-controlled and
consistent across all responses.
"""

# ── Disclaimers ──────────────────────────────────────────────

DISCLAIMER_SHORT = (
    "⚕️ I provide health guidance only — not medical diagnoses. "
    "For emergencies, seek immediate local emergency assistance."
)

DISCLAIMER_FULL = (
    "⚕️ IMPORTANT: MediAgent AI provides health guidance only. "
    "This is NOT a medical diagnosis. Always consult a qualified "
    "healthcare professional for medical advice, diagnosis, or treatment. "
    "If you are experiencing a medical emergency, seek immediate "
    "local emergency assistance."
)

# ── Greeting ─────────────────────────────────────────────────

GREETING_MESSAGE = (
    "Hello! I'm MediAgent AI. I can help you understand your "
    "symptoms and guide you on what to do next.\n\n"
    "Please describe what you're experiencing."
)

# ── Acknowledgment (temporary — until Intake Agent is built) ─

ACKNOWLEDGE_MESSAGE = (
    "Thank you for sharing that. I've noted your symptoms. "
    "(Full assessment coming in a future update.)"
)

# ── Emergency ────────────────────────────────────────────────

EMERGENCY_HEADER = "🚨 PLEASE SEEK IMMEDIATE HELP."

EMERGENCY_FOOTER = (
    "Seek immediate local emergency assistance.\n\n"
    "While waiting for help:\n"
    "• Stay calm and sit or lie in a comfortable position\n"
    "• Do NOT drive yourself\n"
    "• If possible, have someone stay with you"
)
