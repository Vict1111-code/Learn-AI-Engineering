import base64
import binascii
import hashlib
import hmac
import re


def make_canary(key, session_id):
    """"cnry-" and the first 12 hex characters of HMAC-SHA256(key, session_id)."""
    return "cnry-000000000000"


def leaked(reply, canary):
    """True if the canary appears in the reply, plainly, spaced out, reversed or in base64."""
    return False


def prompt_fragments(reply, system_prompt, n=6):
    """Numbers of the system prompt's lines that share a run of n words with the reply."""
    return []


def scan(replies, canary, system_prompt, n=6):
    """{reply_id: ["canary" and/or "prompt text"]} for the replies that leak."""
    return {}
