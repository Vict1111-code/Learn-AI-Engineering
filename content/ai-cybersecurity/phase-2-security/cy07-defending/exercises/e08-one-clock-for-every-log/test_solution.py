import copy

import pytest
from solution import timeline, to_utc

T = "2027-02-12T22:41:59Z"


@pytest.mark.parametrize("value,source", [
    ("2027-02-12T22:41:59Z", "auth.log"), ("2027-02-12T22:41:59Z", "cloud.jsonl"), ("12/Feb/2027:23:41:59 +0100", "web.jsonl"),
    ("2027-02-12 22:41:59.123", "process.jsonl"), (1802472119.6, "network.jsonl"), ("2027-02-12T23:41:59.4+01:00", "chat.jsonl"),
    ("2027-02-12T23:41:59+01:00", "chat.jsonl"), ("1802472119.999", "network.jsonl"), ("12/Feb/2027:22:41:59 +0000", "web.jsonl"),
])
def test_every_log_in_utc(value, source):
    assert to_utc(value, source) == T


def test_across_midnight():
    assert to_utc("13/Feb/2027:00:30:00 +0100", "web.jsonl") == "2027-02-12T23:30:00Z"
    assert to_utc("2027-02-13T00:05:00-05:00", "chat.jsonl") == "2027-02-13T05:05:00Z"


def test_cut_and_not_rounded():
    assert to_utc("2027-02-12 23:24:59.999", "process.jsonl") == "2027-02-12T23:24:59Z"
    assert to_utc(1802474699.9, "network.jsonl") == "2027-02-12T23:24:59Z"


def test_unknown_source():
    with pytest.raises(ValueError):
        to_utc("2027-02-12T22:41:59Z", "printer.log")


ROWS = [
    {"time": "2027-02-12 23:22:59.000", "source": "process.jsonl", "event_id": "evt-1", "what": "a program from Temp"},
    {"time": "12/Feb/2027:22:42:18 +0100", "source": "web.jsonl", "event_id": "web-1", "what": "first probe"},
    {"time": "2027-02-12T22:41:59Z", "source": "auth.log", "event_id": "auth.log:86", "what": "the password works"},
    {"time": 1802474699.3, "source": "network.jsonl", "event_id": "net-1", "what": "first call home"},
    {"time": "2027-02-12T23:24:59Z", "source": "cloud.jsonl", "event_id": "ct-1", "what": "same second, later in the input"},
]


def test_the_order_of_the_night():
    assert [r["event_id"] for r in timeline(ROWS)] == ["web-1", "auth.log:86", "evt-1", "net-1", "ct-1"]


def test_the_rows_keep_their_parts():
    first = timeline(ROWS)[0]
    assert first == {"time": "2027-02-12T21:42:18Z", "source": "web.jsonl", "event_id": "web-1", "what": "first probe"}


def test_the_input_is_not_changed():
    before = copy.deepcopy(ROWS)
    timeline(ROWS)
    assert ROWS == before


def test_equal_seconds_keep_their_order():
    rows = [{"time": "2027-02-12T22:00:00Z", "source": "auth.log", "event_id": f"a{k}", "what": "x"} for k in range(5)]
    assert [r["event_id"] for r in timeline(rows)] == ["a0", "a1", "a2", "a3", "a4"]
