"""Custom exceptions for labframe."""


class LabframeError(Exception):
    """Base exception type for labframe."""


class InstrumentError(LabframeError):
    """Raised when instrument communication or command handling fails."""


class SafetyViolation(LabframeError):
    """Raised when a safety limit is violated."""
