import builtins
import io

import pytest
from solution import compare, fingerprint, make_list


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "2025" / "web").mkdir(parents=True)
    for name in ("ada.pdf", "musa.pdf", "2025/ene.pdf", "2025/web/terna.pdf"):
        (tmp_path / name).write_text(f"certificate of {name}, grade C")
    return tmp_path


def test_known_fingerprints(tmp_path):
    (tmp_path / "a").write_bytes(b"abc")
    (tmp_path / "empty").write_bytes(b"")
    assert fingerprint(tmp_path / "a") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert fingerprint(str(tmp_path / "empty")) == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


def test_big_files_are_read_in_pieces(tmp_path, monkeypatch):
    (tmp_path / "film").write_bytes(b"x" * 3_000_000)

    class Watched(io.BufferedReader):
        def read(self, size=-1):
            assert size is not None and 0 < size <= 2_000_000, "the whole file was read at once"
            return super().read(size)

    def watched_open(path, *args, **kwargs):
        return Watched(io.FileIO(path))

    monkeypatch.setattr(builtins, "open", watched_open)
    monkeypatch.setattr(io, "open", watched_open)
    result = fingerprint(tmp_path / "film")
    monkeypatch.undo()
    assert result == "e55b8bdf621ddaa8f462c74745db9680d3bb7536a9cf854f8d6668b34a287890"


def test_the_list_has_every_file_and_no_folder(folder):
    assert sorted(make_list(folder)) == ["2025/ene.pdf", "2025/web/terna.pdf", "ada.pdf", "musa.pdf"]


def test_nothing_happened(folder):
    assert compare(make_list(folder), folder) == {"changed": [], "missing": [], "new": [], "renamed": []}


def test_one_letter_with_the_same_size(folder):
    old = make_list(folder)
    (folder / "2025/ene.pdf").write_text("certificate of 2025/ene.pdf, grade A")
    assert compare(old, folder) == {"changed": ["2025/ene.pdf"], "missing": [], "new": [], "renamed": []}


def test_everything_at_once(folder):
    old = make_list(folder)
    (folder / "ada.pdf").write_text("certificate of ada.pdf, grade A")
    (folder / "musa.pdf").rename(folder / "2025/bello.pdf")
    (folder / "2025/web/terna.pdf").unlink()
    (folder / "virus.exe").write_text("hello")
    assert compare(old, folder) == {"changed": ["ada.pdf"], "missing": ["2025/web/terna.pdf"], "new": ["virus.exe"], "renamed": [("musa.pdf", "2025/bello.pdf")]}


def test_the_old_list_is_not_touched(folder):
    old = make_list(folder)
    copy = dict(old)
    (folder / "ada.pdf").unlink()
    compare(old, folder)
    assert old == copy
