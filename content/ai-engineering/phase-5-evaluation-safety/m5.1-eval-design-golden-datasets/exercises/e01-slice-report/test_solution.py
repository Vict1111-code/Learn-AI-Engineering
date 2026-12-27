from solution import flag_slices, slice_report, worst_cases


def make():
    rows = []
    for i in range(40):
        rows.append({"id": i, "topic": "delivery", "language": "en", "passed": i % 10 != 0})           # 36/40
    for i in range(20):
        rows.append({"id": 100 + i, "topic": "refund", "language": "en", "passed": i % 4 != 0})        # 15/20
    for i in range(10):
        rows.append({"id": 200 + i, "topic": "refund", "language": "pcm", "passed": i % 2 == 0})       # 5/10
    for i in range(3):
        rows.append({"id": 300 + i, "topic": "product", "language": "ha", "passed": i == 0})           # 1/3
    rows.append({"id": 400, "language": "en", "passed": True})                                         # no topic
    return rows


def test_report():
    r = slice_report(make(), ["topic", "language"])
    assert r[("all", "all")] == {"n": 74, "pass_rate": round(58 / 74, 4), "small": False}
    assert r[("topic", "refund")] == {"n": 30, "pass_rate": round(20 / 30, 4), "small": False}
    assert r[("language", "pcm")] == {"n": 10, "pass_rate": 0.5, "small": False}
    assert r[("language", "ha")]["small"] is True and r[("topic", "product")]["n"] == 3
    assert r[("topic", None)] == {"n": 1, "pass_rate": 1.0, "small": True}
    assert len(r) == 1 + 4 + 3


def test_flags_sorted_and_without_small_slices():
    r = slice_report(make(), ["topic", "language"])
    assert flag_slices(r, {}) == [("language", "pcm"), ("topic", "refund")]
    assert r[("language", "en")]["pass_rate"] == round(52 / 61, 4)


def test_targets_by_key_and_by_slice():
    r = slice_report(make(), ["topic", "language"])
    assert flag_slices(r, {"language": 0.5, ("topic", "refund"): 0.6}) == []
    assert flag_slices(r, {("topic", "delivery"): 0.95}, default=0.4) == [("topic", "delivery")]


def test_min_size():
    r = slice_report(make(), ["topic"], min_size=31)
    assert r[("topic", "refund")]["small"] is True and r[("topic", "delivery")]["small"] is False


def test_worst_cases():
    rows = make()
    assert [c["id"] for c in worst_cases(rows, "language", "pcm")] == [201, 203, 205]
    assert [c["id"] for c in worst_cases(rows, "topic", "refund", limit=10)] == [100, 104, 108, 112, 116, 201, 203, 205, 207, 209]
    assert worst_cases(rows, "topic", "missing") == []
