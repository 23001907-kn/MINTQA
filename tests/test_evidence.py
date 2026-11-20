from src.evidence import evidence_status
import pytest


def test_discovered_article_is_not_verified():
    assert evidence_status(None) == "missing"
    assert evidence_status("https://vi.wikipedia.org/wiki/H%C3%A0_N%E1%BB%99i") == "unverified"
    with pytest.raises(ValueError):
        evidence_status("https://en.wikipedia.org/wiki/Hanoi")
