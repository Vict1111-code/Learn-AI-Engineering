import hashlib
from datetime import date
from urllib.parse import urlsplit, urlunsplit


def normalize_url(url):
    return url


def article_id(url):
    return hashlib.sha256(url.encode()).hexdigest()[:12]


def ingest(items, today, days=7):
    return [dict(i, id=article_id(i["url"])) for i in items], []


def to_chunks(record, size, overlap):
    raise NotImplementedError
