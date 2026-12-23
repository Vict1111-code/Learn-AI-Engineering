"""Compares two Nmap scans, and looks only at what the permission allows.

python3 scan_report.py permission.json before.xml after.xml
"""
import json
import sys
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from ipaddress import ip_address, ip_network

NEEDED = ("networks", "excluded", "first_day", "last_day", "hours", "actions")


# ---- the permission
def inside(ip, places):
    return any(ip in ip_network(place, strict=False) for place in places)


def right_hour(hour, start, end):
    if start == end:
        return True
    if start < end:
        return start <= hour < end
    return hour >= start or hour < end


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


# ---- the scans
def clean(text):
    """The other computer wrote this. It must not be able to begin a new line in our report."""
    return "".join(c if c.isprintable() else " " for c in text)


def service_name(service):
    if service is None or not (service.get("name") or service.get("product")):
        return "unknown?"
    if service.get("method") != "probed":
        return clean(service.get("name") or "unknown") + "?"
    product = " ".join(x for x in (service.get("product"), service.get("version")) if x)
    return clean(product if service.get("product") else service.get("name"))


def read_scan(xml_text):
    """When the scan began, all computers in it, and the open ports."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        raise ValueError("This is not XML. Did you use nmap -oX?") from None
    if root.tag != "nmaprun":
        raise ValueError("This XML does not come from Nmap.")
    hosts, ports = [], {}
    for host in root.iter("host"):
        address = next((a.get("addr") for a in host.iter("address") if a.get("addrtype") in ("ipv4", "ipv6")), None)
        if not address:
            continue
        hosts.append(address)
        for port in host.iter("port"):
            state = port.find("state")
            if state is not None and state.get("state") == "open":
                ports[(address, f"{port.get('portid')}/{port.get('protocol')}")] = service_name(port.find("service"))
    return datetime.fromtimestamp(int(root.get("start")), timezone.utc), hosts, ports


def place(key):
    address, port = key
    number, protocol = port.split("/")
    return ip_address(address).version, ip_address(address), int(number), protocol


def compare(before, after):
    changes = []
    for key in sorted(set(before) | set(after), key=place):
        if key not in before:
            changes.append(("new", *key, after[key]))
        elif key not in after:
            changes.append(("gone", *key, before[key]))
        elif before[key] != after[key]:
            changes.append(("changed", *key, after[key]))
    return changes


# ---- the report
def build(permission, before, after):
    """The text of the report, and whether everything was allowed."""
    refused, allowed = {}, []
    for when, hosts, ports in (before, after):
        for address in hosts:
            reason = why_not(permission, address, when, "scan")
            if reason:
                refused[address] = reason
        allowed.append(ports)
    allowed = [{key: name for key, name in ports.items() if key[0] not in refused} for ports in allowed]
    lines = ["SCAN REPORT", f"Before: {before[0]:%Y-%m-%d %H:%M} UTC", f"After:  {after[0]:%Y-%m-%d %H:%M} UTC", f"Open ports now: {len(allowed[1])}", ""]
    changes = compare(*allowed)
    if changes:
        lines += [f"{a:<8} {b:<16} {c:<10} {d}" for a, b, c, d in [("CHANGE", "ADDRESS", "PORT", "SERVICE"), *changes]]
    else:
        lines.append("Nothing changed.")
    if refused:
        lines += ["", "WITHOUT PERMISSION, not examined:"] + [f"{a:<16} {refused[a]}" for a in sorted(refused, key=lambda a: (ip_address(a).version, ip_address(a)))]
    return "\n".join(lines), not refused


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        sys.exit(f"I cannot open the file {path}.")
    except UnicodeDecodeError:
        sys.exit(f"{path} is not a text file.")


def main(words):
    if len(words) != 3:
        sys.exit("Use it like this: python3 scan_report.py permission.json before.xml after.xml")
    texts = [read(path) for path in words]
    try:
        permission = json.loads(texts[0])
    except json.JSONDecodeError:
        sys.exit(f"{words[0]} is not JSON.")
    scans = []
    for path, text in zip(words[1:], texts[1:]):
        try:
            scans.append(read_scan(text))
        except (ValueError, TypeError) as problem:
            sys.exit(f"{path}: {problem}")
    try:
        text, clean_test = build(permission, *scans)
    except ValueError as problem:
        sys.exit(f"{words[0]}: {problem}")
    print(text)
    return 0 if clean_test else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
