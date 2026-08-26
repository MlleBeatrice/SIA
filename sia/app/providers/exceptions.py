"""
SIA Provider Exceptions.

Custom exceptions for provider errors.
These give clear, actionable error messages without exposing secrets.
"""


class ProviderError(Exception):
    """Base exception for all provider errors."""
    pass


class ProviderConfigurationError(ProviderError):
    """Raised when a provider is not properly configured (missing key, bad config)."""
    pass


class ProviderAuthenticationError(ProviderError):
    """Raised when the API key is invalid or revoked (HTTP 401)."""
    pass


class ProviderQuotaError(ProviderError):
    """Raised when the account has insufficient balance (HTTP 402)."""
    pass


class ProviderRateLimitError(ProviderError):
    """Raised when rate limited (HTTP 429). Check Retry-After header."""

    def __init__(self, message: str, retry_after: int = None):
        super().__init__(message)
        self.retry_after = retry_after


class ProviderRequestError(ProviderError):
    """Raised when the request is malformed (HTTP 400)."""
    pass


class ProviderResponseError(ProviderError):
    """Raised when the response cannot be parsed or is unexpected."""
    pass


class ProviderTimeoutError(ProviderError):
    """Raised when the API request times out."""
    pass


class ProviderServerError(ProviderError):
    """Raised on server-side errors (HTTP 5xx)."""
    pass
