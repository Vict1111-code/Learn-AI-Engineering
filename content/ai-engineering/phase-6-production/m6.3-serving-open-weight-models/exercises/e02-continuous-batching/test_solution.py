from solution import continuous_batching, static_batching

LENGTHS = [3, 10, 2, 2, 4, 1]


def test_static():
    r = static_batching(LENGTHS, 2)
    assert r["finish"] == [3, 10, 12, 12, 16, 13]
    assert r["steps"] == 16
    assert r["mean_latency"] == 11.0
    assert r["utilization"] == 0.688


def test_continuous():
    r = continuous_batching(LENGTHS, 2)
    # r2 takes r0's slot at step 3, r3 takes r2's at 5, r4 takes r3's at 7, r5 takes r1's at 10
    assert r["finish"] == [3, 10, 5, 7, 11, 11]
    assert r["steps"] == 11
    assert r["mean_latency"] == 7.83
    assert r["utilization"] == 1.0


def test_more_slots_than_requests():
    r = continuous_batching([5, 1], 4)
    assert r["finish"] == [5, 1] and r["steps"] == 5 and r["utilization"] == 0.3
    assert static_batching([5, 1], 4)["finish"] == [5, 1]


def test_long_reply_hurts_static_only():
    lengths = [200, 5, 5, 5, 5, 5, 5, 5]
    s, c = static_batching(lengths, 4), continuous_batching(lengths, 4)
    assert s["steps"] == 205 and c["steps"] == 200
    assert c["mean_latency"] < s["mean_latency"] / 3
