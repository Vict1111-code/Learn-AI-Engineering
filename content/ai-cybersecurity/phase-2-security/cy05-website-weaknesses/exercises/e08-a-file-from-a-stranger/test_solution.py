import re

import pytest
from solution import find, kind, save

PNG = bytes.fromhex("89504e470d0a1a0a") + b"picture"
JPG = bytes.fromhex("ffd8ffe0") + b"picture"
PDF = b"%PDF-1.7 text"
NAME = r"[0-9a-f]{32}\.(png|jpg|pdf)"


@pytest.mark.parametrize("data,want", [
    (PNG, "png"), (JPG, "jpg"), (PDF, "pdf"), (b"", None), (b"<h1>hello</h1>", None), (b"GIF89a", None), (PNG[:7], None), (b"x" + PNG, None), (b"PDF-1.7", None), (b"\xff\xd8", None),
])
def test_kind(data, want):
    assert kind(data) == want


def test_save_and_find(tmp_path):
    for data, ending in ((PNG, "png"), (JPG, "jpg"), (PDF, "pdf")):
        stored, shown = save(data, "card.jpg", tmp_path)
        assert re.fullmatch(NAME, stored) and stored.endswith("." + ending) and shown == "card.jpg"
        assert (tmp_path / stored).read_bytes() == data == find(stored, tmp_path).read_bytes()
    assert len(list(tmp_path.iterdir())) == 3


def test_the_same_name_twice_is_two_files(tmp_path):
    a, _ = save(PNG, "card.png", tmp_path)
    b, _ = save(PNG + b"2", "card.png", tmp_path)
    assert a != b and find(a, tmp_path).read_bytes() == PNG


@pytest.mark.parametrize("name,shown", [
    ("../../settings.py", "settings.py"), ("C:\\Users\\ada\\card.png", "card.png"), ("/etc/hostname", "hostname"), ("a/b\\c.pdf", "c.pdf"),
    ("line\nbreak.png", "line_break.png"), ("tab\there", "tab_here"), ("", "file"), ("folder/", "file"), ("   ", "file"), ("x" * 300, "x" * 100), ("Karte für Ọlá.png", "Karte für Ọlá.png"),
    ("<b>card</b>.png", "b>.png"),
])
def test_the_name_is_only_for_reading(tmp_path, name, shown):
    inside = tmp_path / "uploads"
    inside.mkdir()
    stored, got = save(PNG, name, inside)
    assert got == shown and re.fullmatch(NAME, stored)
    assert [p.name for p in tmp_path.iterdir()] == ["uploads"] and [p.name for p in inside.iterdir()] == [stored]


@pytest.mark.parametrize("data,name", [(b"<h1>I am a page</h1>", "card.png"), (b"", "card.png"), (b"GIF89a", "x.gif")])
def test_wrong_files_are_refused_and_not_written(tmp_path, data, name):
    with pytest.raises(ValueError):
        save(data, name, tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_the_largest_file(tmp_path):
    save(PNG.ljust(2_000_000, b"x"), "a", tmp_path)
    with pytest.raises(ValueError):
        save(PNG.ljust(2_000_001, b"x"), "a", tmp_path)
    assert len(list(tmp_path.iterdir())) == 1


def test_nothing_is_ever_replaced(tmp_path, monkeypatch):
    import secrets
    monkeypatch.setattr(secrets, "token_hex", lambda n=None: "a" * 32)
    save(PNG, "a", tmp_path)
    with pytest.raises(FileExistsError):
        save(PNG + b"second", "a", tmp_path)
    assert (tmp_path / ("a" * 32 + ".png")).read_bytes() == PNG


@pytest.mark.parametrize("stored", ["", "x", "../notes.db", "/etc/hostname", "notes.db", "a" * 32, "a" * 32 + ".exe", "A" * 32 + ".png", "a" * 32 + ".png\n", "../" + "a" * 32 + ".png", "a" * 31 + ".png"])
def test_find_accepts_only_our_own_names(tmp_path, stored):
    folder = tmp_path / "uploads"
    folder.mkdir()
    for p in (tmp_path / "notes.db", folder / "notes.db", folder / ("a" * 32), folder / ("a" * 32 + ".exe"), folder / ("a" * 32 + ".png"), tmp_path / ("a" * 32 + ".png")):
        p.write_bytes(b"x")
    assert find(stored, folder) is None


def test_find_needs_a_real_file(tmp_path):
    assert find("b" * 32 + ".png", tmp_path) is None
    (tmp_path / ("c" * 32 + ".png")).mkdir()
    assert find("c" * 32 + ".png", tmp_path) is None
