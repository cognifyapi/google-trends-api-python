"""Python client for the CognifyAPI Google Trends API."""

from .client import DEFAULT_BASE_URL, GoogleTrendsAPI
from .exceptions import (
    APIError,
    AuthenticationError,
    GoogleTrendsAPIError,
    RateLimitError,
)
from .models import TrendsResult

__all__ = [
    "GoogleTrendsAPI",
    "TrendsResult",
    "GoogleTrendsAPIError",
    "AuthenticationError",
    "RateLimitError",
    "APIError",
    "DEFAULT_BASE_URL",
]

__version__ = "0.1.2"
