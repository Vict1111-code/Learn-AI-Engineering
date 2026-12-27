import hashlib
import json


class IdempotentHandler:
    def __init__(self, handler):
        raise NotImplementedError

    @staticmethod
    def scope(tenant, key):
        raise NotImplementedError

    def call(self, key, body):
        raise NotImplementedError

    def call_for(self, tenant, key, body):
        raise NotImplementedError
