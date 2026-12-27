"""A WSGI adapter, so gunicorn (or python server.py) can serve the App over HTTP.

In production, World would wrap real providers and a real store, and API keys would come from the platform's secret
store through environment variables; the App code stays the same.
"""
import json
import time
from wsgiref.simple_server import make_server

from kora_world import World
from service import create_app

_app = create_app(World())
_START = time.monotonic()
REASONS = {200: "OK", 400: "Bad Request", 401: "Unauthorized", 404: "Not Found", 429: "Too Many Requests",
           500: "Internal Server Error", 503: "Service Unavailable"}


def app(environ, start_response):
    headers = {k[5:].replace("_", "-").title(): v for k, v in environ.items() if k.startswith("HTTP_")}
    body = None
    if environ.get("REQUEST_METHOD") == "POST":
        size = int(environ.get("CONTENT_LENGTH") or 0)
        try:
            body = json.loads(environ["wsgi.input"].read(min(size, 64_000)) or b"null")
        except ValueError:
            body = "not json"
    status, out_headers, out = _app.handle(environ.get("REQUEST_METHOD", "GET"), environ.get("PATH_INFO", "/"),
                                           headers, body, time.monotonic() - _START)
    data = json.dumps(out).encode()
    start_response(f"{status} {REASONS.get(status, '')}", list(out_headers.items()) + [("Content-Length", str(len(data)))])
    return [data]


if __name__ == "__main__":
    make_server("127.0.0.1", 8080, app).serve_forever()
