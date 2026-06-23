"""
MediAgent AI — Emergency Safety Agent

Deterministic keyword-based emergency scanner.
Scans user messages for 5 critical emergency red flags.
"""


class EmergencySafetyAgent:
    """Scans messages for critical emergency symptoms without using LLMs."""

    # ── Red Flag Keywords ────────────────────────────────────
    CHEST_PAIN_KEYWORDS = [
        "chest pain", "chest tight", "tightness in chest",
        "pain in chest", "chest hurting", "pressure in chest",
        "heart pain", "chest tightness", "pain in my chest",
        "chest hurts", "chest is hurting", "chest is tight",
        "heart hurts", "heart is hurting"
    ]

    BREATHING_KEYWORDS = [
        "can't breathe", "cannot breathe", "difficulty breathing",
        "shortness of breath", "short of breath", "trouble breathing",
        "gasping for air", "hard to breathe", "breathless", "breathlessness"
    ]

    SWEATING_KEYWORDS = [
        "sweating", "sweat", "cold sweat", "profuse sweating",
        "breaking out in a sweat", "sweaty"
    ]

    STROKE_KEYWORDS = [
        "face droop", "face drooping", "drooping face", "facial droop",
        "slurred speech", "speech slurred", "difficulty speaking", "cannot speak",
        "can't speak", "arm weakness", "weakness in arm", "weak arm",
        "can't lift arm", "cannot lift arm", "numbness in arm", "numb arm",
        "numbness on one side"
    ]

    BLEEDING_KEYWORDS = [
        "severe bleeding", "bleeding heavily", "bleeding won't stop",
        "cannot stop bleeding", "losing a lot of blood", "hemorrhage",
        "gushing blood", "heavy bleeding", "bleeding out"
    ]

    UNCONSCIOUS_KEYWORDS = [
        "unconscious", "unconsciousness", "not responding", "passed out",
        "fainted", "fainting", "won't wake up", "loss of consciousness",
        "non-responsive", "collapsed and unresponsive", "insensible"
    ]

    # ── Country Mapping ──────────────────────────────────────
    COUNTRY_MAP = {
        "india": "108",
        "us": "911",
        "usa": "911",
        "united states": "911",
        "eu": "112",
        "europe": "112",
        "uk": "999",
        "united kingdom": "999"
    }

    @staticmethod
    def check(message: str, country: str = "US") -> dict:
        """
        Scan a user message for emergency conditions and map to the appropriate number.

        Args:
            message: The message text to inspect.
            country: The name/code of the country to customize the emergency number.

        Returns:
            A dictionary containing:
                - is_emergency: True if an emergency was detected.
                - rule_id: The ID of the matched red-flag rule, or None.
                - message: Human-readable guidance, or None.
                - emergency_number: The emergency number to call (defaults to 911).
        """
        # Normalize inputs
        norm_msg = message.lower().strip()
        norm_country = country.lower().strip() if country else "us"

        # Resolve emergency number
        emergency_number = EmergencySafetyAgent.COUNTRY_MAP.get(norm_country, "911")

        # 1. Rule RF-01: chest pain + breathing difficulty
        has_chest_pain = any(kw in norm_msg for kw in EmergencySafetyAgent.CHEST_PAIN_KEYWORDS)
        has_breathing = any(kw in norm_msg for kw in EmergencySafetyAgent.BREATHING_KEYWORDS)
        if has_chest_pain and has_breathing:
            return {
                "is_emergency": True,
                "rule_id": "RF-01",
                "message": (
                    "🚨 PLEASE SEEK IMMEDIATE HELP. Your symptoms (chest pain combined with breathing difficulty) "
                    "may indicate a serious cardiac event.\n\n"
                    f"📞 Call emergency services ({emergency_number}) immediately."
                ),
                "emergency_number": emergency_number,
            }

        # 2. Rule RF-02: chest pain + sweating
        has_sweating = any(kw in norm_msg for kw in EmergencySafetyAgent.SWEATING_KEYWORDS)
        if has_chest_pain and has_sweating:
            return {
                "is_emergency": True,
                "rule_id": "RF-02",
                "message": (
                    "🚨 PLEASE SEEK IMMEDIATE HELP. Your symptoms (chest pain combined with sweating) "
                    "may indicate a serious cardiac event.\n\n"
                    f"📞 Call emergency services ({emergency_number}) immediately."
                ),
                "emergency_number": emergency_number,
            }

        # 3. Rule RF-03: stroke FAST signs
        if any(kw in norm_msg for kw in EmergencySafetyAgent.STROKE_KEYWORDS):
            return {
                "is_emergency": True,
                "rule_id": "RF-03",
                "message": (
                    "🚨 PLEASE SEEK IMMEDIATE HELP. You are exhibiting potential signs of a stroke (FAST signs).\n\n"
                    f"📞 Call emergency services ({emergency_number}) immediately."
                ),
                "emergency_number": emergency_number,
            }

        # 4. Rule RF-04: severe bleeding
        if any(kw in norm_msg for kw in EmergencySafetyAgent.BLEEDING_KEYWORDS):
            return {
                "is_emergency": True,
                "rule_id": "RF-04",
                "message": (
                    "🚨 PLEASE SEEK IMMEDIATE HELP. Severe or uncontrollable bleeding is a medical emergency.\n\n"
                    f"📞 Call emergency services ({emergency_number}) immediately."
                ),
                "emergency_number": emergency_number,
            }

        # 5. Rule RF-05: unconsciousness
        if any(kw in norm_msg for kw in EmergencySafetyAgent.UNCONSCIOUS_KEYWORDS):
            return {
                "is_emergency": True,
                "rule_id": "RF-05",
                "message": (
                    "🚨 PLEASE SEEK IMMEDIATE HELP. Loss of consciousness or unresponsiveness is a critical emergency.\n\n"
                    f"📞 Call emergency services ({emergency_number}) immediately."
                ),
                "emergency_number": emergency_number,
            }

        # No emergency detected
        return {
            "is_emergency": False,
            "rule_id": None,
            "message": None,
            "emergency_number": emergency_number,
        }
