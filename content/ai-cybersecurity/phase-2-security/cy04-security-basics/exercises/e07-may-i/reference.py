from datetime import date
from ipaddress import ip_address, ip_network

NEEDED = ("networks", "excluded", "first_day", "last_day", "hours", "actions")


def inside(ip, places):
    return any(ip in ip_network(place, strict=False) for place in places)


def right_hour(hour, start, end):
    if start == end:
        return True
    if start < end:
        return start <= hour < end
    return hour >= start or hour < end                  # over midnight


def why_not(permission, address, when, action):
    """None if it is allowed. Otherwise the reason why it is not."""
    for key in NEEDED:
        if key not in permission:
            raise ValueError(f"The permission says nothing about {key!r}. Ask, and do not guess.")
    try:
        ip = ip_address(address)
    except ValueError:
        return "not an address"
    if inside(ip, permission["excluded"]):
        return "excluded"
    if not inside(ip, permission["networks"]):
        return "not in the permission"
    if not date.fromisoformat(permission["first_day"]) <= when.date() <= date.fromisoformat(permission["last_day"]):
        return "wrong day"
    if not right_hour(when.hour, *permission["hours"]):
        return "wrong hour"
    if action not in permission["actions"]:
        return "wrong action"
    return None
