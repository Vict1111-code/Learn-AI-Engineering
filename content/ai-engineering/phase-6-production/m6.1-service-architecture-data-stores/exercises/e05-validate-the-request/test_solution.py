from solution import safe, validate_message

KEYS = {"kora-ada-7f2c": {"tenant": "kora", "user": "ada", "role": "user"},
        "lumen-zara-91b0": {"tenant": "lumen", "user": "zara", "role": "admin"}}
CONVS = {"c-ada": {"tenant": "kora", "user": "ada"}, "c-zara": {"tenant": "lumen", "user": "zara"}}


def req(path="/conversations/c-ada/messages", method="POST", key="kora-ada-7f2c", body=None):
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    return {"method": method, "path": path, "headers": headers,
            "json": {"content": "Where is my kettle?"} if body is None else body}


def check(r, **kw):
    return validate_message(r, KEYS, CONVS, **kw)


def test_a_good_request_is_cleaned():
    status, body = check(req(body={"content": "  Where is my kettle?\n"}))
    assert status == 200
    assert body == {"tenant": "kora", "user": "ada", "conversation": "c-ada", "content": "Where is my kettle?"}


def test_route_then_method_then_auth():
    assert check(req(path="/conversations/c-ada")) == (404, {"error": "not found"})
    assert check(req(method="GET")) == (405, {"error": "method not allowed"})
    assert check(req(key=None)) == (401, {"error": "unauthorized"})
    assert check(req(key="guess")) == (401, {"error": "unauthorized"})
    r = req()
    r["headers"] = {"authorization": "Bearer kora-ada-7f2c"}      # header names ignore case
    assert check(r)[0] == 200


def test_another_tenants_conversation_looks_missing():
    assert check(req(path="/conversations/c-zara/messages")) == (404, {"error": "not found"})
    assert check(req(path="/conversations/nope/messages")) == (404, {"error": "not found"})


def test_bodies_that_are_not_messages():
    for bad in ([], "hello", {"text": "hi"}, {"content": 42}, {"content": None}):
        assert check(req(body=bad)) == (422, {"error": "invalid body"}), bad
    assert check(req(body={"content": "   \n "})) == (422, {"error": "empty message"})


def test_size_limit_counts_the_cleaned_text():
    assert check(req(body={"content": "a" * 4000}))[0] == 200
    assert check(req(body={"content": "a" * 4001})) == (413, {"error": "message too long"})
    assert check(req(body={"content": " " + "a" * 4000 + " "}))[0] == 200
    assert check(req(body={"content": "abcdef"}), max_chars=5)[0] == 413


def test_junk_never_crashes():
    for junk in (None, [], {"path": None}, {"path": "/conversations/c-ada/messages", "method": "POST", "headers": None}):
        status, body = check(junk)
        assert status in (400, 401, 404) and "error" in body


def test_safe_hides_the_exception_text():
    def leaky(request):
        raise RuntimeError("db password is hunter2")
    assert safe(leaky)({}) == (500, {"error": "internal error"})

    def picky(request):
        return 201, {"id": int(request["n"])}
    assert safe(picky)({"n": "7"}) == (201, {"id": 7})
    assert safe(picky)({}) == (400, {"error": "bad request"})
    assert safe(picky)({"n": "seven"}) == (400, {"error": "bad request"})
