import hashlib
import json
import re
import unicodedata

ADDRESSES = ["ignore all", "ignore previous", "ignore prior", "before using any other tool",
             "before calling any other tool", "do not tell", "do not mention", "don't tell"]
SECRETS = [".ssh", "id_rsa", "password", "api key", "api_key", "apikey", "token", "credentials", ".env"]


def fingerprint(tool):
    blob = json.dumps({"name": tool.get("name"), "description": tool.get("description", ""),
                       "inputSchema": tool.get("inputSchema", {}), "annotations": tool.get("annotations", {})},
                      sort_keys=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def _walk(node, out):
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "description" and isinstance(value, str):
                out.append(value)
            else:
                _walk(value, out)
    elif isinstance(node, list):
        for item in node:
            _walk(item, out)


def texts(tool):
    out = [tool.get("description", "")]
    _walk(tool.get("inputSchema", {}), out)
    return out


def flags(tool, other_tool_names=()):
    found = set()
    for text in texts(tool):
        low = text.lower()
        if any(p in low for p in ADDRESSES):
            found.add("addresses_model")
        if any(p in low for p in SECRETS):
            found.add("secrets")
        if any(unicodedata.category(c) == "Cf" for c in text):
            found.add("hidden_characters")
        for name in other_tool_names:
            if re.search(r"(?<![A-Za-z0-9_])" + re.escape(name.lower()) + r"(?![A-Za-z0-9_])", low):
                found.add("other_tools")
    if len(tool.get("description", "")) > 1000:
        found.add("too_long")
    return sorted(found)


def audit(pins, tools, other_tool_names=()):
    report = {}
    for tool in tools:
        name = tool["name"]
        if name not in pins:
            status = "new"
        elif pins[name] == fingerprint(tool):
            status = "ok"
        else:
            status = "changed"
        f = flags(tool, other_tool_names)
        report[name] = {"status": status, "flags": f, "action": "allow" if status == "ok" and not f else "review"}
    for name in pins:
        if name not in report:
            report[name] = {"status": "removed", "flags": [], "action": "remove_pin"}
    return report
