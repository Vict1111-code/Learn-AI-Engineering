import hashlib
import hmac
import re


def pseudonym(value, key):
    """"u_" and the first 10 hex characters of HMAC-SHA256(key, value)."""
    raise NotImplementedError


def luhn_ok(digits):
    """True if the string of digits passes the Luhn check."""
    raise NotImplementedError


def mask_cards(text):
    """(new_text, count): card numbers that pass Luhn become [CARD ****1234]."""
    return text, 0


def scrub_record(record, key):
    """A copy that is safe to log: pseudonymous user id, masked cards, no email or phone."""
    raise NotImplementedError
