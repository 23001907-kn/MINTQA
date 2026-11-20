"""Small, bounded HTTP client for Wikimedia JSON APIs.

No request is made until the caller supplies a real operator contact in the
User-Agent. Callers are responsible for persisting response provenance.
"""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class WikimediaError(RuntimeError):
    pass


def retry_after(value: str | None, now: datetime | None = None) -> float:
    if not value:
        return 0.0
    try:
        return max(0.0, float(value))
    except ValueError:
        try:
            dt = parsedate_to_datetime(value)
            return max(0.0, (dt - (now or datetime.now(timezone.utc))).total_seconds())
        except (TypeError, ValueError, OverflowError):
            return 0.0


class WikidataClient:
    def __init__(self, user_agent: str, contact: str, timeout: float = 30,
                 max_retries: int = 3, delay: float = 2):
        if not contact or not contact.strip() or not user_agent.strip():
            raise ValueError("User-Agent and operator contact are required")
        if timeout <= 0 or not 0 <= max_retries <= 10 or delay < 0:
            raise ValueError("invalid request bounds")
        self.user_agent = f"{user_agent} ({contact})"
        self.timeout, self.max_retries, self.delay = timeout, max_retries, delay
        self._last_request: float | None = None

    def get_json(self, endpoint: str, params: dict[str, str]) -> dict:
        url = endpoint + "?" + urlencode(params)
        for attempt in range(self.max_retries + 1):
            if self._last_request is not None:
                time.sleep(max(0, self.delay - (time.monotonic() - self._last_request)))
            request = Request(url, headers={"User-Agent": self.user_agent, "Accept": "application/json"})
            self._last_request = time.monotonic()
            try:
                with urlopen(request, timeout=self.timeout) as response:
                    content = response.read()
                data = json.loads(content)
                if not isinstance(data, dict):
                    raise WikimediaError("response must be a JSON object")
                return data
            except HTTPError as exc:
                if exc.code not in (429, 500, 502, 503, 504) or attempt == self.max_retries:
                    raise WikimediaError(f"HTTP {exc.code}") from exc
                wait = max(2 ** attempt, retry_after(exc.headers.get("Retry-After")))
            except (URLError, TimeoutError) as exc:
                if attempt == self.max_retries:
                    raise WikimediaError("network retries exhausted") from exc
                wait = 2 ** attempt
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise WikimediaError("malformed JSON response") from exc
            time.sleep(wait)
        raise WikimediaError("request failed")

    def sparql(self, endpoint: str, query: str) -> list[dict]:
        data = self.get_json(endpoint, {"query": query, "format": "json"})
        try:
            bindings = data["results"]["bindings"]
            if not isinstance(bindings, list) or any(not isinstance(row, dict) for row in bindings):
                raise ValueError
            return bindings
        except (KeyError, TypeError, ValueError) as exc:
            raise WikimediaError("invalid SPARQL JSON response") from exc
