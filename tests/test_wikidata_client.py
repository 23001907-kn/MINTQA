from io import BytesIO
from urllib.error import HTTPError, URLError
import pytest
from src.wikidata_client import WikidataClient, WikimediaError, retry_after


class Response(BytesIO):
    pass


def test_response_and_empty(monkeypatch):
    monkeypatch.setattr("src.wikidata_client.urlopen", lambda *a, **k: Response(b'{"results":{"bindings":[]}}'))
    assert WikidataClient("MINTQA/0.1", "test@example.invalid", delay=0).sparql("https://example.invalid", "SELECT * WHERE {}") == []


def test_invalid_response(monkeypatch):
    monkeypatch.setattr("src.wikidata_client.urlopen", lambda *a, **k: Response(b'{}'))
    with pytest.raises(WikimediaError):
        WikidataClient("MINTQA/0.1", "test@example.invalid", delay=0).sparql("https://example.invalid", "x")


def test_retry_and_timeout(monkeypatch):
    sleeps = []
    monkeypatch.setattr("src.wikidata_client.time.sleep", sleeps.append)
    attempts = []
    def fail(*a, **k):
        attempts.append(1)
        raise URLError("timeout")
    monkeypatch.setattr("src.wikidata_client.urlopen", fail)
    with pytest.raises(WikimediaError):
        WikidataClient("MINTQA/0.1", "test@example.invalid", max_retries=2, delay=0).get_json("https://example.invalid", {})
    assert len(attempts) == 3
    assert 1 in sleeps and 2 in sleeps


def test_retry_after(monkeypatch):
    sleeps = []
    monkeypatch.setattr("src.wikidata_client.time.sleep", sleeps.append)
    calls = []
    def rate_limit(*a, **k):
        calls.append(1)
        if len(calls) == 1:
            raise HTTPError("https://example.invalid", 429, "limited", {"Retry-After": "7"}, None)
        return Response(b'{}')
    monkeypatch.setattr("src.wikidata_client.urlopen", rate_limit)
    assert WikidataClient("MINTQA/0.1", "test@example.invalid", max_retries=1, delay=0).get_json("https://example.invalid", {}) == {}
    assert 7 in sleeps and retry_after("bad") == 0
