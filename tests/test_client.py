import pytest
import requests

from google_trends_api import (
    APIError,
    AuthenticationError,
    GoogleTrendsAPI,
    GoogleTrendsAPIError,
    RateLimitError,
)


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload
        self.text = text
        self.reason = ""

    def json(self):
        if self._payload is None:
            raise ValueError("no json")
        return self._payload


class FakeSession:
    def __init__(self, response=None, error=None):
        self.response = response or FakeResponse(payload={"status": "success"})
        self.error = error
        self.calls = []

    def get(self, url, params=None, headers=None, timeout=None):
        self.calls.append({"url": url, "params": params, "headers": headers, "timeout": timeout})
        if self.error:
            raise self.error
        return self.response

    def close(self):
        pass


def make(response=None, error=None):
    session = FakeSession(response, error)
    return GoogleTrendsAPI(api_key="k", session=session), session


def test_missing_key_raises(monkeypatch):
    monkeypatch.delenv("COGNIFY_API_KEY", raising=False)
    with pytest.raises(AuthenticationError):
        GoogleTrendsAPI()


def test_key_from_env(monkeypatch):
    monkeypatch.setenv("COGNIFY_API_KEY", "envkey")
    assert GoogleTrendsAPI().api_key == "envkey"


def test_trending_now_request():
    client, session = make()
    result = client.trending_now(country="IN", enable_related=True, article_count=2)
    call = session.calls[0]
    assert call["url"] == "https://api.cognifyapi.com/google-trends-now"
    assert call["headers"] == {"x-cognifyapi-key": "k"}
    assert call["params"] == {
        "country": "IN",
        "time": "4",
        "enableRelated": "true",
        "enableTimeSeries": "false",
        "tz": "300",
        "articleCount": 2,
    }
    assert result.status == "success"


def test_explore_params():
    client, session = make()
    client.explore("bitcoin", enable_interest_over_time=True)
    params = session.calls[0]["params"]
    assert params["keyword"] == "bitcoin"
    assert params["enableInterestByOverTime"] == "true"
    assert params["enableRelatedQueries"] == "true"
    assert session.calls[0]["url"].endswith("/trends-explore-search-terms")


def test_compare_params():
    client, session = make()
    client.compare("python", "rust")
    call = session.calls[0]
    assert call["url"].endswith("/trends-explore-compare-search-terms")
    assert call["params"]["keywordOne"] == "python"
    assert call["params"]["keywordTwo"] == "rust"


def test_simple_endpoints():
    client, session = make()
    client.searched_queries()
    client.suggestions("ele")
    client.autocomplete("tes")
    client.categories()
    urls = [c["url"].rsplit("/", 1)[1] for c in session.calls]
    assert urls == [
        "trends-searched-queries",
        "trends-suggestions",
        "getGoogleSearchAutoComplete",
        "getTrendingCategories",
    ]
    assert session.calls[2]["params"] == {"query": "tes"}


def test_empty_keyword_rejected():
    client, _ = make()
    with pytest.raises(ValueError):
        client.explore("")
    with pytest.raises(ValueError):
        client.compare("a", "")


@pytest.mark.parametrize("status", [401, 403])
def test_auth_errors(status):
    client, _ = make(FakeResponse(status, {"message": "bad key"}))
    with pytest.raises(AuthenticationError, match="bad key"):
        client.categories()


def test_rate_limit():
    client, _ = make(FakeResponse(429, {"error": "slow down"}))
    with pytest.raises(RateLimitError):
        client.categories()


def test_api_error_has_status():
    client, _ = make(FakeResponse(500, text="boom"))
    with pytest.raises(APIError) as info:
        client.categories()
    assert info.value.status_code == 500


def test_invalid_json():
    client, _ = make(FakeResponse(200, payload=None))
    with pytest.raises(APIError):
        client.categories()


def test_network_error():
    client, _ = make(error=requests.ConnectionError("down"))
    with pytest.raises(GoogleTrendsAPIError):
        client.categories()


def test_result_helpers():
    client, _ = make(FakeResponse(200, {"status": "success", "data": [1, 2]}))
    result = client.categories()
    assert result.data == [1, 2]
    assert result.get("status") == "success"
    assert result["data"] == [1, 2]
    assert '"status"' in result.to_json()


def test_context_manager():
    session = FakeSession()
    with GoogleTrendsAPI(api_key="k", session=session) as client:
        client.categories()
    assert len(session.calls) == 1
