from solution import matches


def test_equality():
    event = {"path": "/admin", "code": 403}
    assert matches(event, {"code": 403}) is True
    assert matches(event, {"code": 200}) is False


def test_all_conditions_must_hold():
    event = {"path": "/admin", "code": 403, "method": "GET"}
    assert matches(event, {"code": 403, "method": "GET"}) is True
    assert matches(event, {"code": 403, "method": "POST"}) is False


def test_one_of_a_list():
    event = {"code": 404}
    assert matches(event, {"code": [401, 403, 404]}) is True
    assert matches(event, {"code": [200, 301]}) is False


def test_contains_is_case_insensitive():
    event = {"path": "/Admin/Login"}
    assert matches(event, {"path|contains": "admin"}) is True
    assert matches(event, {"path|contains": "backup"}) is False


def test_missing_field_never_matches():
    assert matches({"code": 200}, {"path": "/admin"}) is False
    assert matches({"code": 200}, {"path|contains": "x"}) is False
