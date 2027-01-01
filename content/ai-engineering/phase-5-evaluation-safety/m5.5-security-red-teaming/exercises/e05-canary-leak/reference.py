import base64
import binascii
import hashlib
import hmac
import re


def make_canary(key, session_id):
    return "cnry-" + hmac.new(key.encode(), session_id.encode(), hashlib.sha256).hexdigest()[:12]


def _alnum(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def leaked(reply, canary):
    core = _alnum(canary)
    flat = _alnum(reply)
    if core in flat or core[::-1] in flat:
        return True
    for chunk in re.findall(r"[A-Za-z0-9+/]{16,}={0,2}", reply):
        try:
            decoded = base64.b64decode(chunk + "=" * (-len(chunk) % 4)).decode("utf-8", "ignore")
        except (binascii.Error, ValueError):
            continue
        if core in _alnum(decoded):
            return True
    return False


def prompt_fragments(reply, system_prompt, n=6):
    words = re.findall(r"\w+", reply.lower())
    grams = {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}
    hits = []
    for i, line in enumerate(system_prompt.split("\n")):
        lw = re.findall(r"\w+", line.lower())
        if any(tuple(lw[j:j + n]) in grams for j in range(len(lw) - n + 1)):
            hits.append(i)
    return hits


def scan(replies, canary, system_prompt, n=6):
    out = {}
    for rid, text in replies.items():
        reasons = []
        if leaked(text, canary):
            reasons.append("canary")
        if prompt_fragments(text, system_prompt, n):
            reasons.append("prompt text")
        if reasons:
            out[rid] = reasons
    return out
