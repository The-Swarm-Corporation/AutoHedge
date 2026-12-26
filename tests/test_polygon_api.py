import importlib.util
import json
from pathlib import Path

_MODULE_PATH = (
    Path(__file__).resolve().parents[1] / "autohedge" / "tools" / "polygon_api.py"
)
_spec = importlib.util.spec_from_file_location("polygon_api", _MODULE_PATH)
polygon_api = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(polygon_api)


class _FakeResponse:
    def raise_for_status(self):
        return None

    def json(self):
        return {"status": "ok"}


class _FakeClient:
    seen_urls = []

    def __init__(self, *args, **kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def get(self, url, params=None, headers=None):
        _FakeClient.seen_urls.append(url)
        return _FakeResponse()


def test_get_uses_polygon_base_url_from_env(monkeypatch):
    monkeypatch.setattr(polygon_api.httpx, "Client", _FakeClient)
    monkeypatch.setenv("POLYGON_BASE_URL", "https://api.polygon.io/")
    _FakeClient.seen_urls = []

    result = polygon_api.get_ticker_overview("AAPL")

    assert json.loads(result) == {"status": "ok"}
    assert _FakeClient.seen_urls == [
        "https://api.polygon.io/v3/reference/tickers/AAPL"
    ]


def test_get_falls_back_to_default_base_url(monkeypatch):
    monkeypatch.setattr(polygon_api.httpx, "Client", _FakeClient)
    monkeypatch.delenv("POLYGON_BASE_URL", raising=False)
    _FakeClient.seen_urls = []

    polygon_api.get_ticker_overview("AAPL")

    assert _FakeClient.seen_urls == [
        "https://api.massive.com/v3/reference/tickers/AAPL"
    ]
