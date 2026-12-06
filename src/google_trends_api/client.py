"""HTTP client for the CognifyAPI Google Trends API."""

from __future__ import annotations

import os
from typing import Any

import requests

from .exceptions import (
    APIError,
    AuthenticationError,
    GoogleTrendsAPIError,
    RateLimitError,
)
from .models import TrendsResult

DEFAULT_BASE_URL = "https://api.cognifyapi.com"
API_KEY_ENV_VAR = "COGNIFY_API_KEY"
API_KEY_HEADER = "x-cognifyapi-key"


def _flag(value: bool) -> str:
    """The API expects booleans as the strings ``"true"`` / ``"false"``."""
    return "true" if value else "false"


class GoogleTrendsAPI:
    """Client for the CognifyAPI Google Trends API.

    Args:
        api_key: Your CognifyAPI key. Falls back to the ``COGNIFY_API_KEY``
            environment variable.
        base_url: Override the API host (mostly useful for testing).
        timeout: Request timeout in seconds.
        session: Optionally supply your own ``requests.Session``.
    """

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 30.0,
        session: requests.Session | None = None,
    ) -> None:
        key = api_key or os.environ.get(API_KEY_ENV_VAR)
        if not key:
            raise AuthenticationError(
                f"No API key given. Pass api_key=... or set the {API_KEY_ENV_VAR} "
                "environment variable. Get a key at https://studio.cognifyapi.com/"
            )
        self.api_key = key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._session = session or requests.Session()
        self._owns_session = session is None

    # ------------------------------------------------------------------ #
    # Endpoints
    # ------------------------------------------------------------------ #

    def trending_now(
        self,
        country: str = "US",
        time: str = "4",
        enable_related: bool = False,
        enable_time_series: bool = False,
        tz: str = "300",
        article_count: int = 0,
    ) -> TrendsResult:
        """Live trending topics for a country (``/google-trends-now``)."""
        return self._get(
            "/google-trends-now",
            {
                "country": country,
                "time": time,
                "enableRelated": _flag(enable_related),
                "enableTimeSeries": _flag(enable_time_series),
                "tz": tz,
                "articleCount": article_count,
            },
        )

    def searched_queries(
        self,
        country: str = "US",
        time: str = "now 7-d",
        category: str = "0",
    ) -> TrendsResult:
        """Top / rising searched queries (``/trends-searched-queries``)."""
        return self._get(
            "/trends-searched-queries",
            {"country": country, "time": time, "category": category},
        )

    def explore(
        self,
        keyword: str,
        country: str = "US",
        time: str = "now 7-d",
        sub_region: str = "region",
        category: str = "0",
        enable_related_queries: bool = True,
        enable_interest_by_region: bool = False,
        enable_interest_over_time: bool = False,
    ) -> TrendsResult:
        """Detailed analysis of one keyword (``/trends-explore-search-terms``)."""
        if not keyword:
            raise ValueError("keyword must not be empty")
        return self._get(
            "/trends-explore-search-terms",
            {
                "keyword": keyword,
                "country": country,
                "time": time,
                "subRegion": sub_region,
                "category": category,
                "enableRelatedQueries": _flag(enable_related_queries),
                "enableInterestByRegion": _flag(enable_interest_by_region),
                # The upstream API spells this parameter "enableInterestByOverTime".
                "enableInterestByOverTime": _flag(enable_interest_over_time),
            },
        )

    def compare(
        self,
        keyword_one: str,
        keyword_two: str,
        country: str = "US",
        time: str = "now 7-d",
        sub_region: str = "region",
        category: str = "0",
        enable_related_queries: bool = True,
        enable_interest_by_region: bool = False,
        enable_interest_over_time: bool = False,
    ) -> TrendsResult:
        """Side-by-side comparison of two keywords (``/trends-explore-compare-search-terms``)."""
        if not keyword_one or not keyword_two:
            raise ValueError("both keywords must be non-empty")
        return self._get(
            "/trends-explore-compare-search-terms",
            {
                "keywordOne": keyword_one,
                "keywordTwo": keyword_two,
                "country": country,
                "time": time,
                "subRegion": sub_region,
                "category": category,
                "enableRelatedQueries": _flag(enable_related_queries),
                "enableInterestByRegion": _flag(enable_interest_by_region),
                "enableInterestByOverTime": _flag(enable_interest_over_time),
            },
        )

    def suggestions(self, keyword: str) -> TrendsResult:
        """Predictive trends for a partial keyword (``/trends-suggestions``)."""
        if not keyword:
            raise ValueError("keyword must not be empty")
        return self._get("/trends-suggestions", {"keyword": keyword})

    def autocomplete(self, query: str) -> TrendsResult:
        """Real-time search autocomplete (``/getGoogleSearchAutoComplete``)."""
        if not query:
            raise ValueError("query must not be empty")
        return self._get("/getGoogleSearchAutoComplete", {"query": query})

    def categories(self) -> TrendsResult:
        """Valid category filters for the other endpoints (``/getTrendingCategories``)."""
        return self._get("/getTrendingCategories", {})

    # ------------------------------------------------------------------ #
    # Plumbing
    # ------------------------------------------------------------------ #

    def _get(self, path: str, params: dict[str, Any]) -> TrendsResult:
        url = f"{self.base_url}{path}"
        try:
            response = self._session.get(
                url,
                params=params,
                headers={API_KEY_HEADER: self.api_key},
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise GoogleTrendsAPIError(f"Network error calling {path}: {exc}") from exc

        status = response.status_code
        if status in (401, 403):
            raise AuthenticationError(f"Authentication failed (HTTP {status}): {_message(response)}")
        if status == 429:
            raise RateLimitError(f"Rate limit or quota exceeded: {_message(response)}")
        if status >= 400:
            raise APIError(f"API error (HTTP {status}): {_message(response)}", status_code=status)

        try:
            payload = response.json()
        except ValueError as exc:
            raise APIError("The API returned a response that is not valid JSON.", status_code=status) from exc
        return TrendsResult(payload)

    def close(self) -> None:
        """Close the underlying HTTP session if this client created it."""
        if self._owns_session:
            self._session.close()

    def __enter__(self) -> "GoogleTrendsAPI":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()


def _message(response: requests.Response) -> str:
    """Best-effort extraction of an error message from a failed response."""
    try:
        body = response.json()
    except ValueError:
        return (response.text or response.reason or "").strip()[:200]
    if isinstance(body, dict):
        for key in ("message", "error", "detail"):
            if body.get(key):
                return str(body[key])
    return str(body)[:200]
