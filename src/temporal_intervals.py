"""Conservative interval operations for fully specified Gregorian day bounds."""
from datetime import date

GREGORIAN = 'http://www.wikidata.org/entity/Q1985727'


def day(value):
    if not isinstance(value, dict) or value.get('precision') != 11 or value.get('calendarmodel') != GREGORIAN:
        return None
    if value.get('before', 0) != 0 or value.get('after', 0) != 0:
        return None
    text=value.get('time','')
    try:
        if not text.startswith('+') or len(text) < 11: return None
        return date.fromisoformat(text[1:11])
    except (ValueError,TypeError):
        return None


def interval_compatibility(first, second):
    """Inputs are (inclusive start, inclusive end) Wikidata time objects.

    Only complete, Gregorian, day-precision bounds are compared. Open bounds,
    unrecognized calendars, coarse precision and inconsistent intervals are unknown.
    """
    try:
        a,b=map(day,first); c,d=map(day,second)
    except (TypeError,ValueError):
        return 'UNKNOWN'
    if None in (a,b,c,d) or a>b or c>d:
        return 'UNKNOWN'
    return 'COMPATIBLE' if max(a,c)<=min(b,d) else 'INCOMPATIBLE'
