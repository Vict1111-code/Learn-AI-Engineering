import html
import re
from urllib.parse import urlparse


def host_allowed(url, allowed):
    raise NotImplementedError


def filter_links(text, allowed):
    raise NotImplementedError


def escape_html(text):
    raise NotImplementedError


def leaks_secret(text, secrets):
    raise NotImplementedError


def safe_reply(text, allowed, secrets):
    raise NotImplementedError
