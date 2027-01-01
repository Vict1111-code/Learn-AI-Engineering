from datetime import datetime

import pytest

from solution import due, load, parse_schedule, stamp, tick

FILE = """# Kora MLOps jobs
drift-check;06:00;tickets-daily
retrain;02:30;tickets-weekly

report;07:15;weekly-summary
broken;7:15;x
nameless; 03:00 ;tickets
  ;03:00;tickets
late;24:00;tickets
"""


def test_parse_schedule():
    assert parse_schedule("retrain;02:30;tickets-weekly") == {"name": "retrain", "time": (2, 30), "dataset": "tickets-weekly"}
    assert parse_schedule(" report ; 07:15 ; weekly ")["time"] == (7, 15)
    for bad in ("retrain;02:30", "retrain;2:30;x", ";02:30;x", "retrain;02:30;", "a;23:60;x", "a;24:00;x", "a;02:30;x;y"):
        with pytest.raises(ValueError):
            parse_schedule(bad)


def test_stamp():
    assert stamp(datetime(2027, 1, 5, 2, 31)) == "[05/01/2027 02:31]"


def test_load_keeps_good_lines_and_logs_bad_ones():
    now = datetime(2027, 1, 5, 0, 0)
    schedules, log = load(FILE.splitlines(), now)
    assert [s["name"] for s in schedules] == ["drift-check", "retrain", "report", "nameless"]
    assert log == ["[05/01/2027 00:00] Error: malformed schedule: broken;7:15;x",
                   "[05/01/2027 00:00] Error: malformed schedule: ;03:00;tickets",
                   "[05/01/2027 00:00] Error: malformed schedule: late;24:00;tickets"]


def test_due_catches_up_after_a_restart():
    schedules, _ = load(FILE.splitlines(), datetime(2027, 1, 5))
    assert due(schedules, datetime(2027, 1, 5, 2, 29), set()) == []
    assert due(schedules, datetime(2027, 1, 5, 2, 31), set()) == ["retrain"]
    assert due(schedules, datetime(2027, 1, 5, 8, 0), set()) == ["retrain", "nameless", "drift-check", "report"]
    assert due(schedules, datetime(2027, 1, 5, 8, 0), {("retrain", "2027-01-05")}) == ["nameless", "drift-check", "report"]
    assert "retrain" in due(schedules, datetime(2027, 1, 6, 8, 0), {("retrain", "2027-01-05")})


def test_tick_runs_once_per_day():
    schedules, _ = load(["retrain;02:30;tickets-weekly", "drift-check;06:00;tickets-daily"], datetime(2027, 1, 5))
    calls, done = [], set()
    run = lambda name, dataset: calls.append((name, dataset))
    assert tick(schedules, datetime(2027, 1, 5, 2, 31), done, run) == ["[05/01/2027 02:31] retrain finished"]
    assert tick(schedules, datetime(2027, 1, 5, 2, 32), done, run) == []
    tick(schedules, datetime(2027, 1, 5, 6, 0), done, run)
    assert calls == [("retrain", "tickets-weekly"), ("drift-check", "tickets-daily")]
    assert done == {("retrain", "2027-01-05"), ("drift-check", "2027-01-05")}


def test_a_failing_job_is_logged_retried_and_does_not_stop_others():
    schedules, _ = load(["retrain;02:30;tickets-weekly", "drift-check;02:30;tickets-daily"], datetime(2027, 1, 5))
    done, calls = set(), []

    def run(name, dataset):
        calls.append(name)
        if name == "retrain" and calls.count("retrain") == 1:
            raise RuntimeError("feature store timed out")

    log = tick(schedules, datetime(2027, 1, 5, 2, 30), done, run)
    assert log == ["[05/01/2027 02:30] drift-check finished",
                   "[05/01/2027 02:30] Error: retrain failed: feature store timed out"]
    assert tick(schedules, datetime(2027, 1, 5, 2, 31), done, run) == ["[05/01/2027 02:31] retrain finished"]
    assert calls == ["drift-check", "retrain", "retrain"]
