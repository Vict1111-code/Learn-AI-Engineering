import pytest
from solution import copy_matching

TEXT = "ok 1\nFailed root 203.0.113.9 port\nok 2\nFailed admin 203.0.113.90 port\nFailed ada 203.0.113.9 port\n"


@pytest.fixture
def log(tmp_path):
    p = tmp_path / "auth.log"
    p.write_text(TEXT)
    return p


def test_copies_in_order_and_counts(log, tmp_path):
    out = tmp_path / "out.log"
    assert copy_matching(str(log), str(out), " 203.0.113.9 ") == 2
    assert out.read_text() == "Failed root 203.0.113.9 port\nFailed ada 203.0.113.9 port\n"


def test_source_is_unchanged(log, tmp_path):
    copy_matching(str(log), str(tmp_path / "out.log"), "Failed")
    assert log.read_text() == TEXT


def test_nothing_found(log, tmp_path):
    out = tmp_path / "out.log"
    assert copy_matching(str(log), str(out), "nobody") == 0
    assert out.read_text() == ""


def test_missing_source(tmp_path):
    out = tmp_path / "out.log"
    assert copy_matching(str(tmp_path / "missing.log"), str(out), "x") is None
    assert not out.exists()


def test_evidence_is_never_overwritten(log, tmp_path):
    out = tmp_path / "out.log"
    out.write_text("yesterday's evidence\n")
    with pytest.raises(FileExistsError):
        copy_matching(str(log), str(out), "Failed")
    assert out.read_text() == "yesterday's evidence\n"


def test_damaged_character(tmp_path):
    p = tmp_path / "odd.log"
    p.write_bytes(b"Failed \xff one\nFailed two\n")
    assert copy_matching(str(p), str(tmp_path / "out.log"), "Failed") == 2
