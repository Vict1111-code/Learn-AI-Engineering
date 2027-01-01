SECRET_KEYS = {"password", "secret", "token", "api_key", "apikey", "access_token", "private_key"}
PREFIXES = ("sk-", "ghp_", "xoxb-", "AKIA")


def is_secret_key(key):
    return isinstance(key, str) and key.lower().replace("-", "_") in SECRET_KEYS


def looks_like_secret(value):
    return isinstance(value, str) and len(value) >= 20 and value.startswith(PREFIXES)


def _walk(value, path, key_is_secret, found):
    if key_is_secret or looks_like_secret(value):
        found.append(path)
        return "[REDACTED]"
    if isinstance(value, dict):
        return {k: _walk(v, f"{path}.{k}", is_secret_key(k), found) for k, v in value.items()}
    if isinstance(value, list):
        return [_walk(v, f"{path}[{i}]", False, found) for i, v in enumerate(value)]
    return value


def find_secrets(value):
    found = []
    _walk(value, "$", False, found)
    return found


def redact(value):
    return _walk(value, "$", False, [])
