import pytest
from solution import parse_commit


def test_simple():
    assert parse_commit("fix: handle empty file") == {
        "type": "fix", "scope": None, "breaking": False, "description": "handle empty file"}


def test_scope_and_bang():
    out = parse_commit("feat(api)!: drop v1 endpoints")
    assert out["scope"] == "api" and out["breaking"] is True


def test_breaking_in_body():
    out = parse_commit("refactor: split module\n\nBREAKING CHANGE: import path changed")
    assert out["breaking"] is True


@pytest.mark.parametrize("bad", ["", "update stuff", "feature: x", "fix:no space", "fix: ", "fix(): x"])
def test_rejects(bad):
    with pytest.raises(ValueError):
        parse_commit(bad)
