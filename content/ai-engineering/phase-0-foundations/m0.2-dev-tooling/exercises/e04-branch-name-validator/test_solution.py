import pytest
from solution import validate_branch


@pytest.mark.parametrize("ok", ["main", "develop", "feat/login-retry", "fix/a1b", "release/1.4.0", "hotfix/x-y-z"])
def test_valid(ok):
    assert validate_branch(ok) == (True, "")


@pytest.mark.parametrize("bad", [
    "fix", "Fix/my-branch", "feat/My Branch", "feat/ab", "feat/-lead", "feat/trail-",
    "feat/double--hyphen", "wip/stuff", "release/1.4", "a/b/c", "feat/" + "x" * 41,
])
def test_invalid_with_reason(bad):
    ok, reason = validate_branch(bad)
    assert ok is False and isinstance(reason, str) and reason
