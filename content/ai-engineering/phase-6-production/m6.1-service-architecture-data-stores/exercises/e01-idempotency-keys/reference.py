import hashlib
import json

CONFLICT = (409, {"error": "key reused with a different request"})


class IdempotentHandler:
    def __init__(self, handler):
        self.handler = handler
        self.calls = 0
        self._seen = {}

    @staticmethod
    def scope(tenant, key):
        return f"{tenant}:{key}"

    @staticmethod
    def _fingerprint(body):
        return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()

    def _run(self, body):
        self.calls += 1
        return self.handler(body)

    def call(self, key, body):
        if key is None:
            return self._run(body)
        fp = self._fingerprint(body)
        if key in self._seen:
            seen_fp, result = self._seen[key]
            return result if seen_fp == fp else CONFLICT
        result = self._run(body)
        if result[0] < 500:
            self._seen[key] = (fp, result)
        return result

    def call_for(self, tenant, key, body):
        return self.call(None if key is None else self.scope(tenant, key), body)
