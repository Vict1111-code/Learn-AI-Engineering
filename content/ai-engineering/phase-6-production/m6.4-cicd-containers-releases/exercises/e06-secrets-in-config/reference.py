import json
import re

NAMES = ("password", "secret", "token", "api_key", "apikey", "private_key")
SHAPES = [re.compile(r"sk-[A-Za-z0-9_-]{20,}"), re.compile(r"AKIA[A-Z0-9]{16}"), re.compile(r"ghp_[A-Za-z0-9]{36}")]


def secret_name(key):
    key = str(key).lower()
    return any(n in key for n in NAMES)


def looks_like_key(value):
    return any(s.fullmatch(value) for s in SHAPES)


def is_reference(value):
    return (value.startswith("${") and value.endswith("}")) or value.startswith("secret://")


def find_secrets(config):
    found = []

    def walk(node, path, named):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}" if path else str(k), secret_name(k))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]", named)
        elif isinstance(node, str) and node and not is_reference(node):
            if looks_like_key(node):
                found.append((path, "looks like a key"))
            elif named:
                found.append((path, "secret-named key"))

    walk(config, "", False)
    return sorted(found)


def mask(value):
    return value[:4] + "****" if len(value) > 8 else "****"


def scan_text(text):
    try:
        data = json.loads(text)
    except ValueError:
        return None
    if not isinstance(data, dict):
        return None
    return find_secrets(data)
