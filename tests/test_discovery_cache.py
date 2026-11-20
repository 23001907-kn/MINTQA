from pathlib import Path
from src.cache import CachedClient
from src.discovery import query_for, parse_results
import pytest

class Client:
    def __init__(self): self.calls=0
    def get_json(self, endpoint, params):
        self.calls+=1
        return {"results":{"bindings":[]}}


def test_discovery_and_cache(tmp_path):
    assert 'LIMIT 10 OFFSET 0' in query_for('Q1',['P50'],10)
    with pytest.raises(ValueError): query_for('Q1; DROP',['P50'],10)
    client=Client(); cached=CachedClient(client,tmp_path)
    assert parse_results(cached.get_json('https://example.invalid', {'query':'x'})) == []
    cached.get_json('https://example.invalid', {'query':'x'})
    assert client.calls == 1 and cached.hits == 1 and cached.misses == 1
    replay=CachedClient(client,tmp_path,offline=True)
    replay.get_json('https://example.invalid', {'query':'x'})
    with pytest.raises(RuntimeError): replay.get_json('https://example.invalid', {'query':'y'})
