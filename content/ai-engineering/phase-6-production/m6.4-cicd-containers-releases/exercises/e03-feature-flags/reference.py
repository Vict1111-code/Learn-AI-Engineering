import hashlib


def bucket(flag_name, user_id):
    return int(hashlib.sha256(f"{flag_name}:{user_id}".encode()).hexdigest(), 16) % 100


def is_on(flag, tenant, user_id):
    if not flag.get("enabled", False):
        return False
    if tenant in flag.get("deny_tenants", []):
        return False
    if tenant in flag.get("allow_tenants", []):
        return True
    return bucket(flag.get("name", ""), user_id) < flag.get("percent", 0)


def variant(flags, tenant, user_id, default):
    for flag, value in flags:
        if is_on(flag, tenant, user_id):
            return value
    return default


def share_on(flag, tenant, user_ids):
    return round(sum(is_on(flag, tenant, u) for u in user_ids) / len(user_ids), 3) if user_ids else 0.0
