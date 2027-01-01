from datetime import datetime

import pytest

from solution import durations, key_times, parse, render, timeline

LOGS = {
    "gateway": ["2027-01-05T14:18:00Z INFO 412 requests in the last minute, 0 errors",
                "2027-01-05T14:20:05Z ERROR 503 for tenant kora after 30.0 s",
                "",
                "2027-01-05T14:31:40Z ERROR 503 for tenant lumen after 30.0 s",
                "2027-01-05T14:33:00Z INFO error rate back under 0.5%"],
    "model": ["2027-01-05T14:20:05Z ERROR provider timeout after 30 s",
              "2027-01-05T14:24:00Z WARN breaker for primary is open"],
    "alerts": ["2027-01-05T14:17:00Z INFO test page acknowledged",
               "2027-01-05T14:26:05Z WARN page: availability burn rate 14.4 over 1 h"],
    "oncall": ["2027-01-05T14:28:10Z INFO Ada acknowledged the page",
               "2027-01-05T14:31:05Z INFO mitigated: traffic moved to the fallback provider",
               "2027-01-05T14:40:00Z INFO incident closed"],
}


def test_parse():
    e = parse("gateway", "2027-01-05T14:20:05Z ERROR 503 for tenant kora")
    assert e == {"time": datetime(2027, 1, 5, 14, 20, 5), "source": "gateway", "level": "ERROR", "message": "503 for tenant kora"}
    for bad in ("2027-01-05 14:20:05 ERROR x", "2027-01-05T14:20:05Z FATAL x", "hello"):
        with pytest.raises(ValueError):
            parse("gateway", bad)


def test_timeline_merges_in_time_order():
    events = timeline(LOGS)
    assert len(events) == 11
    assert events[0]["message"] == "test page acknowledged"
    same_second = [e["source"] for e in events if e["time"] == datetime(2027, 1, 5, 14, 20, 5)]
    assert same_second == ["gateway", "model"]
    assert [e["time"] for e in events] == sorted(e["time"] for e in events)


def test_key_times_ignore_events_before_the_start():
    key = key_times(timeline(LOGS))
    assert key == {"start": datetime(2027, 1, 5, 14, 20, 5), "detected": datetime(2027, 1, 5, 14, 26, 5),
                   "mitigated": datetime(2027, 1, 5, 14, 31, 5), "end": datetime(2027, 1, 5, 14, 31, 40)}


def test_durations():
    assert durations(key_times(timeline(LOGS))) == {"to_detect": 6.0, "to_mitigate": 11.0, "user_impact": 11.6}


def test_no_errors_means_no_incident():
    quiet = {"gateway": LOGS["gateway"][:1], "alerts": LOGS["alerts"][:1]}
    key = key_times(timeline(quiet))
    assert key == {"start": None, "detected": None, "mitigated": None, "end": None}
    assert durations(key) == {"to_detect": None, "to_mitigate": None, "user_impact": None}


def test_render():
    lines = render(timeline(LOGS))
    assert lines[1] == "14:18:00 gateway  INFO 412 requests in the last minute, 0 errors"
    assert lines[2] == "14:20:05 gateway  ERROR 503 for tenant kora after 30.0 s"
    assert lines[-1] == "14:40:00 oncall   INFO incident closed"
