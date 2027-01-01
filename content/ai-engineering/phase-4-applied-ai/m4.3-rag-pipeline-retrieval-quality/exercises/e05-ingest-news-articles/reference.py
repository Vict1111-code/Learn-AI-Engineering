import hashlib
from datetime import date
from urllib.parse import urlsplit, urlunsplit


def normalize_url(url):
    parts = urlsplit(url.strip())
    scheme = parts.scheme.lower()
    if scheme == "http":
        scheme = "https"
    path = parts.path.rstrip("/")
    return urlunsplit((scheme, parts.netloc.lower(), path, "", ""))


def article_id(url):
    return hashlib.sha256(normalize_url(url).encode("utf-8")).hexdigest()[:12]


def _fingerprint(body):
    return " ".join(body.lower().split())


def ingest(items, today, days=7):
    records, skipped = [], []
    urls, bodies = set(), set()
    for item in items:
        headline = (item.get("headline") or "").strip()
        body = (item.get("body") or "").strip()
        if not headline or not body:
            skipped.append((item.get("url"), "empty"))
            continue
        try:
            day = date.fromisoformat(item.get("date") or "")
        except ValueError:
            skipped.append((item["url"], "bad date"))
            continue
        if day > today:
            skipped.append((item["url"], "future date"))
            continue
        if (today - day).days >= days:
            skipped.append((item["url"], "too old"))
            continue
        url = normalize_url(item["url"])
        if url in urls:
            skipped.append((item["url"], "duplicate url"))
            continue
        fp = _fingerprint(body)
        if fp in bodies:
            skipped.append((item["url"], "duplicate body"))
            continue
        urls.add(url)
        bodies.add(fp)
        records.append({"id": article_id(url), "url": url, "date": day.isoformat(), "headline": headline, "body": body})
    return records, skipped


def to_chunks(record, size, overlap):
    if overlap < 0 or overlap >= size:
        raise ValueError("overlap must be at least 0 and smaller than size")
    words = record["body"].split()
    step = size - overlap
    chunks = []
    start = 0
    while start < len(words):
        window = words[start:start + size]
        chunks.append({"id": f"{record['id']}#{len(chunks)}", "article_id": record["id"], "date": record["date"],
                       "text": f"{record['headline']} ({record['date']})\n" + " ".join(window)})
        if start + size >= len(words):
            break
        start += step
    return chunks
