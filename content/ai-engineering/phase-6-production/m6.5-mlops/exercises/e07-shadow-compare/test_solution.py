from solution import accuracy, agreement, disagreements, p95, shadow_report


def rec(live, shadow, truth=None, live_ms=40, shadow_ms=45):
    return {"live": live, "shadow": shadow, "truth": truth, "live_ms": live_ms, "shadow_ms": shadow_ms}


def week(shadow_ms=45):
    records = []
    for i in range(100):
        truth = "billing" if i % 2 else "delivery"
        if i < 60:
            records.append(rec(truth, truth, truth, 30 + i % 20, shadow_ms))
        elif i < 80:
            records.append(rec("delivery", "app", "app" if i < 75 else None, 40, shadow_ms))
        elif i < 90:
            records.append(rec("billing", "returns", "billing", 40, shadow_ms))
        else:
            records.append(rec("returns", "returns", None, 40, shadow_ms))
    return records


def test_agreement():
    assert agreement(week()) == 0.7
    assert agreement([]) == 1.0


def test_disagreements():
    assert disagreements(week()) == [("delivery", "app", 20), ("billing", "returns", 10)]
    assert disagreements(week(), top=1) == [("delivery", "app", 20)]
    assert disagreements([rec("a", "c"), rec("a", "b"), rec("z", "a")]) == [("a", "b", 1), ("a", "c", 1), ("z", "a", 1)]


def test_accuracy_uses_labelled_records_only():
    assert accuracy(week(), "live") == 0.8235
    assert accuracy(week(), "shadow") == 0.8824
    assert accuracy([rec("a", "a")], "live") is None


def test_p95_nearest_rank():
    assert p95(list(range(1, 101))) == 95
    assert p95([7]) == 7
    assert p95([5, 1, 3]) == 5
    assert p95([]) is None


def test_report_ready():
    r = shadow_report(week())
    assert r["labelled"] == 85 and r["decision"] == "ready for canary"
    assert r["live_p95"] == 48 and r["shadow_p95"] == 45


def test_report_other_decisions():
    assert shadow_report(week(), min_labelled=90)["decision"] == "wait for labels"
    assert shadow_report(week(shadow_ms=60))["decision"] == "too slow"
    swapped = [dict(r, live=r["shadow"], shadow=r["live"]) for r in week()]
    assert shadow_report(swapped)["decision"] == "not better"
