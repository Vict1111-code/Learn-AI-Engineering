import datetime
import hashlib
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


def normalize_url(url):
    raise NotImplementedError


def article_id(url):
    raise NotImplementedError


def add_article(store, record):
    raise NotImplementedError


def last_days(store, today, days=7):
    raise NotImplementedError


def training_text(records, separator="\n<|endoftext|>\n"):
    raise NotImplementedError
