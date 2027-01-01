SECRET_KEYS = {"password", "secret", "token", "api_key", "apikey", "access_token", "private_key"}
PREFIXES = ("sk-", "ghp_", "xoxb-", "AKIA")


def is_secret_key(key):
    return key in SECRET_KEYS


def looks_like_secret(value):
    return False


def find_secrets(value):
    # Only looks at the top level.
    if isinstance(value, dict):
        return ["$." + k for k in value if is_secret_key(k)]
    return []


def redact(value):
    raise NotImplementedError
