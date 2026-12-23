import pytest
from solution import StreamDecoder, fit_history, price, truncate

VOCAB = {i: bytes([i]) for i in range(256)} | {256: b"mai", 257: b"ze ", 258: "₦".encode()[:2], 259: "₦".encode()[2:] + b"5"}


def test_stream_waits_for_the_rest_of_a_character():
    d = StreamDecoder(VOCAB)
    assert [d.push(t) for t in (256, 257, 258, 259)] == ["mai", "ze ", "", "₦5"] and d.finish() == ""


def test_stream_with_single_bytes():
    d, text = StreamDecoder(VOCAB), "ọjọ́ 🙂!"
    parts = [d.push(b) for b in text.encode()]
    assert "".join(parts) == text and "\ufffd" not in "".join(parts)
    assert parts[-5:-1] == ["", "", "", "🙂"]


def test_stream_that_ends_too_early():
    d = StreamDecoder(VOCAB)
    assert d.push(258) == "" and d.finish() == "\ufffd"


def test_stream_with_invalid_bytes():
    d = StreamDecoder(VOCAB)
    assert d.push(255) == "\ufffd" and d.push(65) == "A"


def test_two_streams_do_not_mix():
    a, b = StreamDecoder(VOCAB), StreamDecoder(VOCAB)
    a.push(258)
    assert b.push(256) == "mai"


def test_truncate():
    ids = [256, 257, 258, 259]
    assert truncate(ids, VOCAB, 4) == ids and truncate(ids, VOCAB, 99) == ids
    assert truncate(ids, VOCAB, 3) == [256, 257]              # not half a naira sign
    assert truncate(ids, VOCAB, 0) == [] and truncate([258, 259], VOCAB, 1) == []
    assert ids == [256, 257, 258, 259]


def test_price():
    assert price(1000, 500, 2.0, 10.0) == pytest.approx(0.007)


def m(role, content):
    return {"role": role, "content": content}


def words(message):
    return len(message["content"].split())


CHAT = [m("system", "be kind"), m("user", "a b c"), m("assistant", "d e"), m("user", "f g h i"), m("assistant", "j"), m("user", "k l")]


def test_history_keeps_the_newest():
    assert fit_history(CHAT, words, 100) == CHAT
    assert fit_history(CHAT, words, 9) == [CHAT[0], *CHAT[3:]]
    assert fit_history(CHAT, words, 5) == [CHAT[0], *CHAT[4:]]
    assert fit_history(CHAT, words, 4) == [CHAT[0], CHAT[5]]


def test_history_leaves_no_gaps():
    # "f g h i" does not fit. The older and shorter "d e" would, but the chat would have a hole
    assert fit_history(CHAT, words, 8) == [CHAT[0], CHAT[4], CHAT[5]]


def test_system_messages_in_the_middle_are_kept_in_place():
    chat = [m("user", "a b c"), m("system", "x"), m("user", "d")]
    assert fit_history(chat, words, 2) == chat[1:]


def test_history_that_cannot_fit():
    for limit in (1, 3):
        with pytest.raises(ValueError):
            fit_history(CHAT, words, limit)
    with pytest.raises(ValueError):
        fit_history([m("system", "a b c")], words, 2)
    assert fit_history([], words, 5) == []
