import hashlib
import hmac

import pytest
from solution import make_link, open_link

KEY, OTHER = b"k" * 32, b"o" * 32
NOW = 1_800_000_000


def test_the_normal_way():
    link = make_link(7, NOW + 3600, KEY)
    assert link.startswith(f"/share/7/{NOW + 3600}/") and len(link.split("/")[4]) == 64
    assert open_link(link, NOW, KEY) == 7


def test_the_edge_of_the_time():
    link = make_link(7, NOW, KEY)
    assert open_link(link, NOW, KEY) == 7 and open_link(link, NOW + 1, KEY) is None


def test_nobody_changes_the_note_or_the_time():
    _, _, note, until, tag = make_link(7, NOW + 60, KEY).split("/")
    assert open_link(f"/share/8/{until}/{tag}", NOW, KEY) is None
    assert open_link(f"/share/7/{NOW + 9_999_999}/{tag}", NOW, KEY) is None
    assert open_link(f"/share/7/{until}/{tag[:-1]}{'0' if tag[-1] != '0' else '1'}", NOW, KEY) is None
    assert open_link(f"/share/7/{until}/{tag[:-1]}", NOW, KEY) is None
    assert open_link(f"/share/7/{until}/", NOW, KEY) is None


def test_the_key_matters():
    assert open_link(make_link(7, NOW + 60, OTHER), NOW, KEY) is None
    tag = make_link(7, NOW, KEY).split("/")[4]
    for message in (f"7{NOW}", f"7/{NOW}", f"7:{NOW}", f"7.{NOW}", f"7|{NOW}", f"7-{NOW}", f"7,{NOW}", f"7 {NOW}"):
        assert tag != hashlib.sha256(message.encode()).hexdigest(), "anybody can calculate this tag, there is no key in it"


def test_two_numbers_cannot_flow_into_each_other():
    a, b = make_link(1, 23456, KEY), make_link(12, 3456, KEY)
    assert a.split("/")[4] != b.split("/")[4], "put something between the two numbers"
    assert open_link("/share/12/3456/" + a.split("/")[4], 0, KEY) is None


@pytest.mark.parametrize("link", [
    "", "/", "/share", "/share/7", "hello", "/share/7/8/9/10", "/share/seven/eight/nine", "/share///", "/share/7/soon/abc",
    "/share/7/1800000060/ünsicher", "/share/7/1800000060/\udcff", "/share/\udcff/1800000060/abc", "/steal/7/1800000060/abc",
])
def test_nonsense_never_crashes(link):
    assert open_link(link, NOW, KEY) is None


def test_another_word_at_the_beginning_is_another_link():
    assert open_link(make_link(7, NOW + 60, KEY).replace("share", "delete"), NOW, KEY) is None


def test_the_comparison_takes_constant_time(monkeypatch):
    link, calls, real = make_link(7, NOW + 60, KEY), [], hmac.compare_digest
    import solution
    for module in (hmac, solution):
        if hasattr(module, "compare_digest"):
            monkeypatch.setattr(module, "compare_digest", lambda *a: calls.append(1) or real(*a))
    open_link(link, NOW, KEY)
    assert calls, "use hmac.compare_digest and not =="
