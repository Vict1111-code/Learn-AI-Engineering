from datetime import datetime

import pytest

from solution import availability, downtime_seconds, gaps, outages, parse_line, read

LOG = """2027-01-05 14:00:00 - UP
2027-01-05 14:00:05 - UP
2027-01-05 14:00:10 - DOWN
2027-01-05 14:00:15 - DOWN
2027-01-05 14:00:20 - UP
garbage line
2027-01-05 14:01:00 - UP

2027-01-05 14:01:05 - DOWN
2027-01-05 14:01:40 - UP
2027-01-05 14:03:20 - UP
""".splitlines()


def t(s):
    return datetime(2027, 1, 5, *map(int, s.split(":")))


def test_parse_line():
    assert parse_line("2027-01-05 14:20:05 - DOWN") == (t("14:20:05"), "DOWN")
    for bad in ("2027-01-05 14:20:05 - MAYBE", "14:20:05 - UP", "2027-01-05 14:20:05 UP", ""):
        with pytest.raises(ValueError):
            parse_line(bad)


def test_read_skips_bad_lines():
    probes, bad = read(LOG)
    assert len(probes) == 9 and bad == 1
    assert probes[0] == (t("14:00:00"), "UP")


def test_outages():
    probes, _ = read(LOG)
    assert outages(probes) == [(t("14:00:10"), t("14:00:20")), (t("14:01:05"), t("14:01:40"))]
    still_down = probes + [(t("14:03:25"), "DOWN"), (t("14:03:30"), "DOWN")]
    assert outages(still_down)[-1] == (t("14:03:25"), None)
    assert outages([(t("14:00:00"), "DOWN"), (t("14:00:05"), "UP")]) == [(t("14:00:00"), t("14:00:05"))]


def test_downtime_counts_finished_outages():
    probes, _ = read(LOG)
    assert downtime_seconds(probes) == 45
    assert downtime_seconds(probes + [(t("14:03:25"), "DOWN")]) == 45


def test_gaps_show_where_the_prober_was_silent():
    probes, _ = read(LOG)
    assert gaps(probes) == [(t("14:00:20"), t("14:01:00")), (t("14:01:05"), t("14:01:40")), (t("14:01:40"), t("14:03:20"))]
    assert gaps(probes, interval=5, tolerance=10) == [(t("14:01:40"), t("14:03:20"))]


def test_availability():
    probes, _ = read(LOG)
    assert availability(probes) == 0.775
    assert availability(probes + [(t("14:03:40"), "DOWN")]) == 0.7955
    assert availability(probes[:1]) == 1.0
