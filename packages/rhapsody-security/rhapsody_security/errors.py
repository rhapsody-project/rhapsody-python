class SecurityError(Exception):
    """Base error for the security package."""


class AuthenticationError(SecurityError):
    """Raised when authentication fails or is misconfigured."""


class AuthorizationError(SecurityError):
    """Raised when authorization checks fail."""


class TokenError(SecurityError):
    """Raised when token parsing or validation fails."""


class ConfigurationError(SecurityError):
    """Raised when a component is configured incorrectly."""
