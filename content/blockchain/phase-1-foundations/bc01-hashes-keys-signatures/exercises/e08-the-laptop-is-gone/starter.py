import copy


def replace_key(registry: dict, stolen: str, new: str, day: str) -> dict:
    """A new registry, in which one key is stolen and another one begins."""
    raise NotImplementedError


def judge(cert: dict, registry: dict) -> str:
    """"unknown key", "cancelled", "not on the list", "wrong time" or "good"."""
    raise NotImplementedError
