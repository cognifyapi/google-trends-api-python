"""Exceptions raised by google_trends_api."""

from __future__ import annotations


class GoogleTrendsAPIError(Exception):
    """Base class for every error raised by this library."""


class AuthenticationError(GoogleTrendsAPIError):
    """The API key is missing, invalid or not allowed to use the endpoint."""


class RateLimitError(GoogleTrendsAPIError):
    """Too many requests, or the plan's quota has been used up."""


class APIError(GoogleTrendsAPIError):
    """The API answered with an error status or an unreadable body."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
