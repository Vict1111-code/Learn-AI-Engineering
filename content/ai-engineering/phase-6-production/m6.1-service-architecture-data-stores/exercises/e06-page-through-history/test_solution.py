import pytest

from solution import page, walk


def chat(n, conversation="c1", tenant="kora", start=1):
    return [{"id": f"{conversation}-{s}", "tenant": tenant, "conversation": conversation,
             "seq": s, "role": "user" if s % 2 else "assistant", "content": f"message {s}"}
            for s in range(start, start + n)]


def test_first_page_is_the_latest_ten_oldest_first():
    msgs = chat(25)
    p = page(msgs, "kora", "c1")
    assert [m["seq"] for m in p["items"]] == list(range(16, 26))
    assert p["next_before"] == 16


def test_next_pages_and_the_end():
    msgs = chat(25)
    p2 = page(msgs, "kora", "c1", before=16)
    assert [m["seq"] for m in p2["items"]] == list(range(6, 16)) and p2["next_before"] == 6
    p3 = page(msgs, "kora", "c1", before=6)
    assert [m["seq"] for m in p3["items"]] == [1, 2, 3, 4, 5] and p3["next_before"] is None


@pytest.mark.parametrize("n", [0, 1, 10, 11, 20, 21])
def test_every_message_exactly_once(n):
    pages = walk(chat(n), "kora", "c1")
    flat = [s for p in pages for s in p]
    assert sorted(flat) == list(range(1, n + 1)) and len(flat) == len(set(flat))
    assert all(len(p) <= 10 for p in pages)
    if n:
        assert pages[0][-1] == n


def test_a_new_message_does_not_shift_older_pages():
    msgs = chat(25)
    first = page(msgs, "kora", "c1")
    msgs += chat(1, start=26)                      # someone replies while you scroll up
    second = page(msgs, "kora", "c1", before=first["next_before"])
    assert [m["seq"] for m in second["items"]] == list(range(6, 16))


def test_only_this_tenant_and_conversation():
    msgs = chat(5) + chat(5, conversation="c2") + chat(5, tenant="lumen")
    msgs.reverse()                                  # the store gives no order
    p = page(msgs, "kora", "c1")
    assert [(m["tenant"], m["conversation"], m["seq"]) for m in p["items"]] == [("kora", "c1", s) for s in range(1, 6)]
    assert page(msgs, "lumen", "c2")["items"] == []


def test_limit_is_checked():
    for bad in (0, 51, -3, 2.5, "10", True):
        with pytest.raises(ValueError):
            page(chat(3), "kora", "c1", limit=bad)
    assert [len(p) for p in walk(chat(7), "kora", "c1", limit=3)] == [3, 3, 1]
