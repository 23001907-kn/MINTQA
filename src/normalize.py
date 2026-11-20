"""Conservative normalization helpers for Wikidata values."""
import re
import unicodedata


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", value)).strip()


def valid_qid(value: str) -> bool:
    return bool(re.fullmatch(r"Q[1-9][0-9]*", value))


def valid_pid(value: str) -> bool:
    return bool(re.fullmatch(r"P[1-9][0-9]*", value))


def vietnamese_label(labels: dict) -> str | None:
    """Never use a fallback language as a Vietnamese label."""
    entry = labels.get("vi")
    if not isinstance(entry, dict) or entry.get("language") != "vi":
        return None
    value = entry.get("value")
    return normalize_text(value) if isinstance(value, str) and normalize_text(value) else None


def vietnamese_aliases(aliases: dict) -> list[str]:
    """Normalize explicit Vietnamese aliases, with deterministic deduplication."""
    values = aliases.get("vi", [])
    if not isinstance(values, list):
        return []
    result = {normalize_text(v["value"]) for v in values
              if isinstance(v, dict) and v.get("language") == "vi"
              and isinstance(v.get("value"), str) and normalize_text(v["value"])}
    return sorted(result)
