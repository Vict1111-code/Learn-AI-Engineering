import re

STATUS = re.compile(r"HTTP/1\.[0-9] ([0-9]{3})(?: (.*))?")
TRANSIENT = {429, 500, 502, 503, 504}


def parse_response(raw: str) -> dict:
    text = raw.replace("\r\n", "\n")
    head, _, body = text.partition("\n\n")
    lines = head.split("\n")
    m = STATUS.fullmatch(lines[0].strip())
    if not m:
        raise ValueError(f"not an HTTP/1.x status line: {lines[0]!r}")
    headers = {}
    for line in lines[1:]:
        name, sep, value = line.partition(":")
        if not sep or not name.strip():
            raise ValueError(f"not a header: {line!r}")
        key, value = name.strip().lower(), value.strip()
        headers[key] = f"{headers[key]}, {value}" if key in headers else value
    return {"status": int(m.group(1)), "reason": m.group(2) or "", "headers": headers, "body": body}


def decide(response: dict, attempt: int, *, max_attempts: int = 3, base_delay: float = 0.5, max_wait: float = 60) -> tuple:
    status = response["status"]
    if 200 <= status < 300:
        return ("done", None)
    if status not in TRANSIENT:
        return ("stop", f"status {status}")
    if attempt >= max_attempts:
        return ("give up", f"status {status} after {attempt} attempts")
    header = str(response.get("headers", {}).get("retry-after", "")).strip()
    wait = float(header) if header.isdigit() else base_delay * 2 ** (attempt - 1)
    if wait > max_wait:
        return ("give up", f"server asks to wait {wait:g} s")
    return ("retry", float(wait))
