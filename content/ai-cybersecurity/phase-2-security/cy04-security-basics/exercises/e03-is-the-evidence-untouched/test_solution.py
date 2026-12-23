import hashlib

import pytest
from solution import check


def line(name, content, gap="  "):
    return hashlib.sha256(content).hexdigest() + gap + name + "\n"


FILES = {"auth.log": b"Failed password\n", "ports.txt": b"LISTEN 22\n"}
RECEIPT = "".join(line(n, c) for n, c in FILES.items())


def answer(same=(), changed=(), missing=(), extra=()):
    return {"same": list(same), "changed": list(changed), "missing": list(missing), "extra": list(extra)}


def test_all_the_same():
    assert check(FILES, RECEIPT) == answer(same=["auth.log", "ports.txt"])


def test_one_byte_is_enough():
    assert check({**FILES, "auth.log": b"Failed password \n"}, RECEIPT) == answer(["ports.txt"], ["auth.log"])


def test_missing_and_extra():
    assert check({"ports.txt": FILES["ports.txt"], "new.txt": b""}, RECEIPT) == answer(["ports.txt"], missing=["auth.log"], extra=["new.txt"])


def test_everything_is_sorted():
    files = {n: b"x" for n in "cab"}
    assert check(files, "") == answer(extra=["a", "b", "c"])
    assert check({}, "".join(line(n, b"x") for n in "cab")) == answer(missing=["a", "b", "c"])
    assert check(files, "".join(line(n, b"x") for n in "cab"))["same"] == ["a", "b", "c"]
    assert check(files, "".join(line(n, b"y") for n in "cab"))["changed"] == ["a", "b", "c"]


def test_names_with_spaces_and_a_star():
    files = {"photo of the desk.jpg": b"\xff\xd8", "b.bin": b"\x00\x01", " starts with a space": b"1", "two  spaces": b"2"}
    receipt = "".join(line(n, c, " *" if n == "b.bin" else "  ") for n, c in files.items())
    assert check(files, receipt) == answer(sorted(files))


def test_capital_letters_empty_lines_and_an_empty_file():
    receipt = "\n" + hashlib.sha256(b"").hexdigest().upper() + "  empty.txt\n\n"
    assert check({"empty.txt": b""}, receipt) == answer(["empty.txt"])


@pytest.mark.parametrize("bad", [
    "hello", "0" * 63 + "  a.txt", "0" * 65 + "  a.txt", "g" * 64 + "  a.txt", "0" * 64, "0" * 64 + "  ", "0" * 64 + " a.txt", "0" * 64 + "\t\ta.txt",
])
def test_a_damaged_receipt_is_loud(bad):
    with pytest.raises(ValueError):
        check(FILES, RECEIPT + bad + "\n")
