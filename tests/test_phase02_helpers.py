"""Offline tests for normalization and canonical identity."""
from src.normalize import normalize_text, valid_qid, valid_pid, vietnamese_label
from src.deduplicate import fact_id


def test_normalization_and_identifiers():
    assert normalize_text("  Vie\u0323\u0302t   Nam  ") == "Việt Nam"
    assert valid_qid("Q42") and not valid_qid("Q0")
    assert valid_pid("P50") and not valid_pid("Q50")
    assert vietnamese_label({"en": {"language": "en", "value": "Hanoi"}}) is None
    assert vietnamese_label({"vi": {"language": "vi", "value": "Hà Nội"}}) == "Hà Nội"


def test_stable_ids_keep_qualifiers():
    assert fact_id("Q1", "P1", {"b": 2, "a": 1}, {}) == fact_id("Q1", "P1", {"a": 1, "b": 2}, {})
    assert fact_id("Q1", "P1", "Q2", {}) != fact_id("Q1", "P1", "Q2", {"P1": "2020"})
