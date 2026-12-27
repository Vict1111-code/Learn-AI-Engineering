import hashlib
import json


def approval_token(session_user, tool, args):
    raise NotImplementedError


class Gate:
    def __init__(self, policy, orders, max_writes=3):
        raise NotImplementedError

    def check(self, session_user, tool, args, approval=None, idempotency_key=None):
        raise NotImplementedError
