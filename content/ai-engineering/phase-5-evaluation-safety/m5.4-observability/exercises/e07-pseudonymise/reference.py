import hashlib
import hmac
import re

CARD = re.compile(r"(?<![\d-])\d(?:[ -]?\d){12,18}(?![\d-])")


def pseudonym(value, key):
    digest = hmac.new(key.encode(), str(value).encode(), hashlib.sha256).hexdigest()
    return "u_" + digest[:10]


def luhn_ok(digits):
    if not digits.isdigit():
        return False
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def mask_cards(text):
    count = 0

    def repl(m):
        nonlocal count
        digits = re.sub(r"\D", "", m.group(0))
        if 13 <= len(digits) <= 19 and luhn_ok(digits):
            count += 1
            return f"[CARD ****{digits[-4:]}]"
        return m.group(0)

    return CARD.sub(repl, text), count


DROP = ("email", "phone")


def scrub_record(record, key):
    out = {}
    for k, v in record.items():
        if k in DROP:
            continue
        if k == "user_id":
            out[k] = pseudonym(v, key)
        elif k == "text":
            out[k] = mask_cards(v)[0]
        else:
            out[k] = v
    return out
