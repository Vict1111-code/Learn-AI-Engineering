import copy


def replace_key(registry: dict, stolen: str, new: str, day: str) -> dict:
    """A new registry, in which one key is stolen and another one begins."""
    result = copy.deepcopy(registry)
    keys = {k["key"]: k for k in result["keys"]}
    if stolen not in keys or keys[stolen]["status"] != "active":
        raise ValueError("this is not an active key")
    if new in keys:
        raise ValueError("a key is never used a second time")
    keys[stolen].update(status="stolen", until=day)
    result["keys"].append({"key": new, "from": day, "until": "", "status": "active"})
    return result


def judge(cert: dict, registry: dict) -> str:
    """"unknown key", "cancelled", "not on the list", "wrong time" or "good"."""
    key = next((k for k in registry["keys"] if k["key"] == cert["key"]), None)
    if key is None:
        return "unknown key"
    if cert["id"] in registry["cancelled"]:
        return "cancelled"
    if key["status"] == "stolen" and registry["issued"].get(cert["id"]) != cert["sha256"]:
        return "not on the list"
    if cert["issued"] < key["from"] or (key["until"] and cert["issued"] > key["until"]):
        return "wrong time"
    return "good"
