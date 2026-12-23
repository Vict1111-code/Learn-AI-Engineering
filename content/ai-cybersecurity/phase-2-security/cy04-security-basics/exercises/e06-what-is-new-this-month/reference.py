import xml.etree.ElementTree as ET
from ipaddress import ip_address


def service_name(service):
    if service is None or not (service.get("name") or service.get("product")):
        return "unknown?"
    if service.get("method") != "probed":
        return clean(service.get("name") or "unknown") + "?"
    product = " ".join(x for x in (service.get("product"), service.get("version")) if x)
    return clean(product if service.get("product") else service.get("name"))


def clean(text):
    """The other computer wrote this. It must not be able to begin a new line in our report."""
    return "".join(c if c.isprintable() else " " for c in text)


def open_ports(xml_text):
    """Every open port of a scan, and what is behind it."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        raise ValueError("This is not XML. Did you use nmap -oX?") from None
    if root.tag != "nmaprun":
        raise ValueError("This XML does not come from Nmap.")
    found = {}
    for host in root.iter("host"):
        address = next((a.get("addr") for a in host.iter("address") if a.get("addrtype") in ("ipv4", "ipv6")), None)
        for port in host.iter("port"):
            state = port.find("state")
            if address and state is not None and state.get("state") == "open":
                found[(address, f"{port.get('portid')}/{port.get('protocol')}")] = service_name(port.find("service"))
    return found


def place(key):
    address, port = key
    number, protocol = port.split("/")
    return ip_address(address).version, ip_address(address), int(number), protocol


def compare(before, after):
    """What is new, gone or changed between two scans."""
    changes = []
    for key in sorted(set(before) | set(after), key=place):
        if key not in before:
            changes.append(("new", *key, after[key]))
        elif key not in after:
            changes.append(("gone", *key, before[key]))
        elif before[key] != after[key]:
            changes.append(("changed", *key, after[key]))
    return changes
