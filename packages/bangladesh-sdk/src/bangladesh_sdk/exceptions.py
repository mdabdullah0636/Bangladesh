"""SDK exceptions."""


class BangladeshSDKError(Exception):
    """Base SDK exception."""


class OfflineModeError(BangladeshSDKError):
    """Raised when a network operation is attempted in offline mode."""
