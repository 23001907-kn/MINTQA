"""Relation-aware temporal triage; no implicit inference of present validity."""
STABLE = frozenset({'P50', 'P19', 'P20', 'P30'})
TIME_DEPENDENT = frozenset({'P17', 'P131', 'P36', 'P150'})
AMBIGUOUS = frozenset({'P569', 'P570'})


def classify(pid: str, qualifiers: dict) -> str:
    if pid in STABLE:
        return 'relatively_stable'
    if pid in AMBIGUOUS:
        return 'potential_conflict_review'
    if pid in TIME_DEPENDENT:
        return 'qualified_temporal_review' if {'P580','P582','P585'} & qualifiers.keys() else 'unknown_temporal_context'
    return 'unsupported'


def classify_statement(pid: str, statement: dict) -> str:
    """Classify a statement for candidate triage, not evidence verification."""
    if pid in STABLE:
        return "STABLE_CANDIDATE"
    if pid in AMBIGUOUS:
        return "STABLE_CANDIDATE"  # cross-claim conflicts are marked after collection
    if pid in TIME_DEPENDENT:
        qualifiers = statement.get("qualifiers") or {}
        usable = any(isinstance(qualifiers.get(key), list) and any(
            isinstance(snak, dict) and snak.get("snaktype") == "value"
            and snak.get("datatype") == "time" and isinstance(snak.get("datavalue", {}).get("value"), dict)
            for snak in qualifiers.get(key, [])) for key in ("P580", "P582", "P585"))
        return "TEMPORALLY_QUALIFIED" if usable else "TEMPORAL_CONTEXT_UNKNOWN"
    return "UNSUPPORTED"
