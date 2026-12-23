import os
import random
import traceback

import pytest
from solution import load_key, new_seed, save_key


def test_random_and_not_repeatable():
    random.seed(1)
    a = new_seed()
    random.seed(1)
    b = new_seed()
    assert len(a) == len(b) == 32 and a != b, "use the secure source, not the module random"


def test_saved_as_hex_on_one_line_and_loaded_again(tmp_path):
    seed = bytes(range(32))
    save_key(tmp_path / "k", seed)
    assert (tmp_path / "k").read_text() == seed.hex() + "\n"
    assert load_key(tmp_path / "k") == seed


def test_only_for_the_owner(tmp_path):
    before = os.umask(0)            # the most careless computer in the world
    try:
        save_key(tmp_path / "k", bytes(32))
    finally:
        os.umask(before)
    assert os.name == "nt" or (tmp_path / "k").stat().st_mode & 0o777 == 0o600


def test_not_repaired_afterwards(tmp_path, monkeypatch):
    for name in ("chmod", "fchmod"):
        monkeypatch.setattr(os, name, lambda *a, **k: pytest.fail("set the mode when you create the file"), raising=False)
    save_key(tmp_path / "k", bytes(32))


def test_never_overwritten(tmp_path):
    save_key(tmp_path / "k", b"a" * 32)
    with pytest.raises(FileExistsError):
        save_key(tmp_path / "k", b"b" * 32)
    assert load_key(tmp_path / "k") == b"a" * 32


@pytest.mark.parametrize("seed", [b"", b"a" * 31, b"a" * 33])
def test_wrong_length_makes_no_file(tmp_path, seed):
    with pytest.raises(ValueError):
        save_key(tmp_path / "k", seed)
    assert not (tmp_path / "k").exists()


@pytest.mark.parametrize("content", [b"", b"ab" * 31, b"ab" * 31 + b"zq", b"my secret password", b"\xff\xfe\x00"])
def test_damaged_file_says_where_and_never_what(tmp_path, content):
    (tmp_path / "damaged.key").write_bytes(content)
    with pytest.raises(ValueError) as e:
        load_key(tmp_path / "damaged.key")
    shown = "".join(traceback.format_exception(e.value))
    assert "damaged.key" in str(e.value)
    assert not content or content.decode("latin-1") not in str(e.value)
    assert "secret password" not in shown.replace("damaged.key", "")
