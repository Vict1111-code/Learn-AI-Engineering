import pytest
from solution import parse_env


def test_basic_and_comments():
    assert parse_env("# c\n\nA=1\nB = two \n") == {"A": "1", "B": "two"}


def test_quotes_protect_hash_and_equals():
    assert parse_env('URL="http://x/?a=b#frag"\nP=\'p w\'') == {"URL": "http://x/?a=b#frag", "P": "p w"}


def test_inline_comment_unquoted():
    assert parse_env("A=1 # note") == {"A": "1"}
    assert parse_env("A=a#b") == {"A": "a#b"}


def test_export_prefix_and_duplicates():
    assert parse_env("export A=1\nA=2") == {"A": "2"}


def test_split_on_first_equals():
    assert parse_env("A=b=c") == {"A": "b=c"}


@pytest.mark.parametrize("bad", ["JUSTAKEY", "=value"])
def test_bad_lines(bad):
    with pytest.raises(ValueError):
        parse_env(bad)
