import json

from google_trends_api import cli
from google_trends_api.models import TrendsResult


class StubClient:
    last = None

    def __init__(self, api_key=None, timeout=30.0):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass

    def explore(self, keyword, **kwargs):
        StubClient.last = (keyword, kwargs)
        return TrendsResult({"status": "success", "keyword": keyword})

    def categories(self):
        return TrendsResult({"status": "success"})


def test_explore_command(monkeypatch, capsys):
    monkeypatch.setattr(cli, "GoogleTrendsAPI", StubClient)
    code = cli.main(["explore", "bitcoin", "--over-time", "--no-related"])
    out = json.loads(capsys.readouterr().out)
    assert code == 0
    assert out["keyword"] == "bitcoin"
    assert StubClient.last[1]["enable_interest_over_time"] is True
    assert StubClient.last[1]["enable_related_queries"] is False


def test_missing_key_exits_nonzero(monkeypatch, capsys):
    monkeypatch.delenv("COGNIFY_API_KEY", raising=False)
    code = cli.main(["categories"])
    assert code == 1
    assert "No API key" in capsys.readouterr().err
