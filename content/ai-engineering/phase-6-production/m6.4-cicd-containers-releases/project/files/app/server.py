"""A stand-in for the Kora Assist API from Module 6.1, enough to build and run in a container."""
from wsgiref.simple_server import make_server


def app(environ, start_response):
    if environ["PATH_INFO"] == "/health":
        start_response("200 OK", [("Content-Type", "application/json")])
        return [b'{"ok": true}']
    start_response("404 Not Found", [("Content-Type", "application/json")])
    return [b'{"error": "not found"}']


if __name__ == "__main__":
    make_server("0.0.0.0", 8000, app).serve_forever()
