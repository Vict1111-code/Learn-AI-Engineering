import datetime
import hashlib
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

KEYS = ("url", "date", "headline", "body")


def normalize_url(url):
    parts = urlsplit(url)
    query = sorted((k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if not k.startswith("utm_"))
    path = parts.path
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, urlencode(query), ""))


def article_id(url):
    return hashlib.sha256(normalize_url(url).encode("utf-8")).hexdigest()[:16]


def add_article(store, record):
    if any(k not in record for k in KEYS) or not record["body"].strip():
        raise ValueError("incomplete record")
    key = article_id(record["url"])
    old = store.get(key)
    if old is None or record["date"] > old["date"]:
        store[key] = record
        return True
    return False


def last_days(store, today, days=7):
    end = datetime.date.fromisoformat(today)
    chosen = []
    for key, rec in store.items():
        age = (end - datetime.date.fromisoformat(rec["date"])).days
        if 0 <= age <= days - 1:
            chosen.append((rec["date"], key, rec))
    return [rec for _, _, rec in sorted(chosen, key=lambda item: (item[0], item[1]))]


def training_text(records, separator="\n<|endoftext|>\n"):
    return separator.join(r["headline"] + "\n\n" + r["body"] for r in records)
