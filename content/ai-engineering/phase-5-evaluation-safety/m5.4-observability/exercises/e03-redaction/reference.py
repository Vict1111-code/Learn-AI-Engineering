import re

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
PHONE_CANDIDATE = re.compile(r"\+?\(?\d[\d\s()-]*\d")


def _phone(match):
    return "[PHONE]" if sum(c.isdigit() for c in match.group()) >= 10 else match.group()


def redact(text):
    text, emails = EMAIL.subn("[EMAIL]", text)
    phones = sum(1 for m in PHONE_CANDIDATE.finditer(text) if sum(c.isdigit() for c in m.group()) >= 10)
    return PHONE_CANDIDATE.sub(_phone, text), emails + phones


def redact_record(record):
    if isinstance(record, str):
        return redact(record)[0]
    if isinstance(record, dict):
        return {k: redact_record(v) for k, v in record.items()}
    if isinstance(record, list):
        return [redact_record(v) for v in record]
    return record


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def leaks(records):
    return sum(any(redact(s)[1] for s in _strings(r)) for r in records)
