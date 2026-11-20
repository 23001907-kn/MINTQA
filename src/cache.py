"""Deterministic response cache for bounded Wikimedia requests."""
from datetime import datetime, timezone
import hashlib
import json
import os
from uuid import uuid4
from pathlib import Path


class CachedClient:
    def __init__(self, client, directory: Path, ttl_seconds: int = 86400, offline: bool = False):
        self.client, self.directory = client, Path(directory)
        self.ttl, self.offline = ttl_seconds, offline
        self.hits = self.misses = 0
        self.last_retrieved_at = None
        self.last_cache_hit = False

    def get_json(self, endpoint: str, params: dict[str, str]) -> dict:
        key = hashlib.sha256(json.dumps([endpoint, params], sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        path = self.directory / (key + '.json')
        if path.exists():
            entry = json.loads(path.read_text(encoding='utf-8'))
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(entry['retrieved_at'])).total_seconds()
            if self.offline or 0 <= age <= self.ttl:
                self.hits += 1
                self.last_retrieved_at = entry['retrieved_at']
                self.last_cache_hit = True
                return entry['response']
        self.misses += 1
        if self.offline:
            raise RuntimeError('cache miss during offline replay')
        response = self.client.get_json(endpoint, params)
        self.directory.mkdir(parents=True, exist_ok=True)
        entry = {'endpoint': endpoint, 'params': params, 'retrieved_at': datetime.now(timezone.utc).isoformat(), 'response': response}
        self.last_retrieved_at = entry['retrieved_at']
        self.last_cache_hit = False
        temp = path.with_name(path.name + "." + uuid4().hex + ".tmp")
        temp.write_text(json.dumps(entry, ensure_ascii=False), encoding="utf-8")
        os.replace(temp, path)
        return response
