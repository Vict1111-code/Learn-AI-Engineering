import hashlib
import json
import re
from collections import OrderedDict


def cache_key(tenant, model, prompt_version, question):
    q = re.sub(r"\s+", " ", question.strip().lower())
    q = q[:-1].rstrip() if q.endswith("?") else q
    return hashlib.sha256(json.dumps([tenant, model, prompt_version, q]).encode()).hexdigest()


class ResponseCache:
    def __init__(self, max_items, ttl_seconds, clock):
        self.max_items, self.ttl, self.clock = max_items, ttl_seconds, clock
        self._items = OrderedDict()
        self.hits = self.misses = 0

    def get(self, key):
        entry = self._items.get(key)
        if entry is None or self.clock() - entry[0] > self.ttl:
            self._items.pop(key, None)
            self.misses += 1
            return None
        self._items.move_to_end(key)
        self.hits += 1
        return entry[1]

    def put(self, key, value):
        self._items[key] = (self.clock(), value)
        self._items.move_to_end(key)
        while len(self._items) > self.max_items:
            self._items.popitem(last=False)

    def invalidate(self, predicate):
        doomed = [k for k, (_, v) in self._items.items() if predicate(v)]
        for k in doomed:
            del self._items[k]
        return len(doomed)

    def stats(self):
        return {"hits": self.hits, "misses": self.misses, "size": len(self._items)}
