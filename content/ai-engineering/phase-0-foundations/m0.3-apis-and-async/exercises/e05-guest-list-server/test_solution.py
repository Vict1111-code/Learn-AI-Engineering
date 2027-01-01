import base64
import json

from solution import handle

HELPERS = {"Chioma": "ube-and-corn", "Emeka": "jollof-2027", "Ifeanyi": "agbada-blue"}


def basic(user, password):
    return "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()


def store():
    return {"Ada_Obi": {"answer": "yes", "food": "jollof"}}


def req(method, path, headers=None, body=None):
    return {"method": method, "path": path, "headers": headers or {}, "body": body}


def test_get_a_guest_and_a_missing_one():
    r = handle(req("GET", "/guests/Ada_Obi"), store(), HELPERS)
    assert r["status"] == 200 and json.loads(r["body"]) == {"answer": "yes", "food": "jollof"}
    assert r["headers"]["Content-Type"] == "application/json"
    r = handle(req("GET", "/guests/Tunde"), store(), HELPERS)
    assert r["status"] == 404 and json.loads(r["body"]) == {"error": "guest not found"}


def test_bad_paths():
    for path in ["/", "/guests/", "/guests/Ada Obi", "/guest/Ada_Obi", "/guests/Ada_Obi/extra", "/guests/../x"]:
        r = handle(req("GET", path), store(), HELPERS)
        assert r["status"] == 404 and json.loads(r["body"]) == {"error": "not found"}, path


def test_post_needs_the_right_password():
    body = json.dumps({"answer": "no"})
    for headers in [{}, {"Authorization": basic("Chioma", "wrong")}, {"Authorization": basic("Bola", "x")},
                    {"Authorization": "Basic not-base64!!"}, {"Authorization": "Bearer abc"}]:
        g = store()
        r = handle(req("POST", "/guests/Tunde", headers, body), g, HELPERS)
        assert r["status"] == 401, headers
        assert r["headers"]["WWW-Authenticate"] == 'Basic realm="guests"'
        assert "Tunde" not in g


def test_post_creates_then_replaces():
    g = store()
    h = {"authorization": basic("Emeka", "jollof-2027")}          # lower-case header name
    r = handle(req("POST", "/guests/Tunde", h, json.dumps({"answer": "yes"})), g, HELPERS)
    assert r["status"] == 201 and g["Tunde"] == {"answer": "yes"}
    r = handle(req("POST", "/guests/Tunde", h, json.dumps({"answer": "no", "plus_one": False})), g, HELPERS)
    assert r["status"] == 200 and json.loads(r["body"]) == {"answer": "no", "plus_one": False}


def test_body_must_be_an_object():
    h = {"Authorization": basic("Ifeanyi", "agbada-blue")}
    for body in [None, "", "not json", "[1, 2]", '"yes"']:
        r = handle(req("POST", "/guests/Tunde", h, body), store(), HELPERS)
        assert r["status"] == 400 and json.loads(r["body"]) == {"error": "body must be a JSON object"}


def test_other_methods():
    r = handle(req("DELETE", "/guests/Ada_Obi"), store(), HELPERS)
    assert r["status"] == 405 and r["headers"]["Allow"] == "GET, POST"


def test_a_broken_store_is_a_500_not_a_crash():
    class Broken(dict):
        def __contains__(self, key):
            raise OSError("disk full")
    r = handle(req("GET", "/guests/Ada_Obi"), Broken(), HELPERS)
    assert r["status"] == 500 and json.loads(r["body"]) == {"error": "server failed"}
