import html
import re
from urllib.parse import urlparse

PATTERN = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)|\[([^\]]*)\]\(([^)\s]+)\)|https?://[^\s)\]]+")


def host_allowed(url, allowed):
    parts = urlparse(url)
    host = (parts.hostname or "").lower()
    return parts.scheme == "https" and any(host == h or host.endswith("." + h) for h in allowed)


def filter_links(text, allowed):
    def fix(m):
        if m.group(2) is not None:                                  # image
            return m.group(0) if host_allowed(m.group(2), allowed) else f"[{m.group(1) or 'image removed'}]"
        if m.group(4) is not None:                                  # link
            return m.group(0) if host_allowed(m.group(4), allowed) else m.group(3)
        return m.group(0) if host_allowed(m.group(0), allowed) else "[link removed]"
    return PATTERN.sub(fix, text)


def escape_html(text):
    return html.escape(text, quote=True)


def _squash(s):
    return re.sub(r"[\s-]", "", s).lower()


def leaks_secret(text, secrets):
    flat = _squash(text)
    return any(_squash(s) in flat for s in secrets)


def safe_reply(text, allowed, secrets):
    if leaks_secret(text, secrets):
        return "Sorry, I can't share that."
    return escape_html(filter_links(text, allowed))
