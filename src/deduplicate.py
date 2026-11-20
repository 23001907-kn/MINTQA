"""Stable statement identities; qualifiers distinguish otherwise similar facts."""
import hashlib
import json
from typing import Any


def canonical_identity(subject: str, predicate: str, value: Any, qualifiers: Any) -> str:
    return json.dumps([subject, predicate, value, qualifiers], ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def fact_id(subject: str, predicate: str, value: Any, qualifiers: Any) -> str:
    identity = canonical_identity(subject, predicate, value, qualifiers)
    return "fact_" + hashlib.sha256(identity.encode("utf-8")).hexdigest()
