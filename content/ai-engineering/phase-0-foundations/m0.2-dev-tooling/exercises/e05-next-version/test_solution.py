import pytest
from solution import next_version, parse_version


def test_parse_version():
    assert parse_version("2.4.1") == (2, 4, 1)
    assert parse_version("v0.10.0") == (0, 10, 0)


@pytest.mark.parametrize("bad", ["1.4", "1.04.0", "1.4.0-beta", "1. 4.0", "", "V1.0.0", "1.4.0.2"])
def test_bad_versions(bad):
    with pytest.raises(ValueError):
        parse_version(bad)


def test_fix_is_a_patch():
    assert next_version("2.4.1", ["fix(api): handle empty body", "docs: typo"]) == "2.4.2"
    assert next_version("2.4.1", ["perf: cache the price table"]) == "2.4.2"


def test_feat_is_a_minor_and_resets_patch():
    assert next_version("2.4.1", ["fix: a", "feat(cli): add --dry-run", "fix: b"]) == "2.5.0"


def test_breaking_is_a_major_both_ways():
    assert next_version("2.4.1", ["feat!: drop the old config file"]) == "3.0.0"
    body = "refactor(settings): rename VAT_RATE\n\nBREAKING CHANGE: VAT_RATE is now TAX_RATE"
    assert next_version("v2.4.1", ["fix: x", body]) == "v3.0.0"


def test_nothing_to_release():
    assert next_version("v1.0.0", ["docs: readme", "chore: bump deps", "wip stuff", ""]) == "v1.0.0"
    assert next_version("1.0.0", []) == "1.0.0"


def test_many_fixes_are_one_bump():
    assert next_version("0.9.9", ["fix: n"] * 10) == "0.9.10"


def test_messages_that_only_look_right_do_not_count():
    # no space after the colon, and a capitalised type: neither follows the format
    assert next_version("1.2.3", ["feat:add thing", "Feat: add thing"]) == "1.2.3"
    # BREAKING CHANGE on the first line is not a footer
    assert next_version("1.2.3", ["docs: BREAKING CHANGE: nothing really"]) == "1.2.3"
