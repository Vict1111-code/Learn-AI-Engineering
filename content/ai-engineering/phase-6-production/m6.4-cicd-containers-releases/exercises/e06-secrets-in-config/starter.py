def secret_name(key):
    raise NotImplementedError


def looks_like_key(value):
    raise NotImplementedError


def is_reference(value):
    raise NotImplementedError


def find_secrets(config):
    return []


def mask(value):
    return value


def scan_text(text):
    raise NotImplementedError
