import hashlib
import json
import re
from collections import OrderedDict


def cache_key(tenant, model, prompt_version, question):
    raise NotImplementedError


class ResponseCache:
    def __init__(self, max_items, ttl_seconds, clock):
        raise NotImplementedError

    def get(self, key):
        raise NotImplementedError

    def put(self, key, value):
        raise NotImplementedError

    def invalidate(self, predicate):
        raise NotImplementedError

    def stats(self):
        raise NotImplementedError
