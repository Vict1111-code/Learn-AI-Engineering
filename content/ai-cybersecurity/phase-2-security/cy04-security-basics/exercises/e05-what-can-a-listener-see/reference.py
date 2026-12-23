from urllib.parse import parse_qs

SECRET_WORDS = ("pass", "pin", "token", "secret")


def stage(packet):
    protocol, info = packet["protocol"], packet["info"]
    if protocol == "DNS":
        return "name lookup"
    if protocol == "TCP" and "[SYN" in info:
        return "greeting"
    if protocol == "TCP" and ("[FIN" in info or "[RST" in info):
        return "goodbye"
    if protocol.startswith("TLS"):
        return "agree on a secret" if "Hello" in info else "secret talk"
    if protocol == "HTTP":
        return "answer" if info.startswith("HTTP/") else "request"
    return None


def stages(packets):
    """The story of a connection, in simple words."""
    result = []
    for packet in packets:
        now = stage(packet)
        if now and (not result or result[-1] != now):
            result.append(now)
    return result


def exposed(packets):
    """Secrets that travelled without encryption: which packet, which field. Never the value."""
    found = []
    for packet in packets:
        if packet["protocol"] != "HTTP":
            continue
        try:
            text = bytes.fromhex(packet["body"]).decode(errors="replace")
        except ValueError:                              # a damaged body
            continue
        for field in parse_qs(text):
            if any(word in field.lower() for word in SECRET_WORDS):
                found.append((packet["info"], field))
    return found
