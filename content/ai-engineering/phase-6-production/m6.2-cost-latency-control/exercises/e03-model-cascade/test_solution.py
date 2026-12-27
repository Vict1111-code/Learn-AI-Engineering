from solution import best_threshold, large_only, run_cascade


def case(i, sc, conf, lc=True):
    return {"id": i, "small_correct": sc, "small_confidence": conf, "large_correct": lc}


CASES = [
    case(1, True, 0.95), case(2, True, 0.90), case(3, True, 0.85), case(4, True, 0.80),
    case(5, False, 0.70), case(6, True, 0.65), case(7, False, 0.55), case(8, False, 0.40),
    case(9, True, 0.35), case(10, False, 0.20, lc=False),
]


def test_run_cascade():
    assert run_cascade(CASES, 0.0, 0.001, 0.01) == {"accuracy": 0.6, "cost": 0.01, "escalated": 0}
    assert run_cascade(CASES, 0.6, 0.001, 0.01) == {"accuracy": 0.8, "cost": 0.05, "escalated": 4}
    assert run_cascade(CASES, 0.75, 0.001, 0.01) == {"accuracy": 0.9, "cost": 0.07, "escalated": 6}
    assert run_cascade(CASES, 1.0, 0.001, 0.01) == {"accuracy": 0.9, "cost": 0.11, "escalated": 10}


def test_large_only():
    assert large_only(CASES, 0.01) == {"accuracy": 0.9, "cost": 0.1, "escalated": 10}


def test_best_threshold():
    ts = [0.0, 0.3, 0.6, 0.75, 0.9, 1.0]
    assert best_threshold(CASES, ts, 0.001, 0.01, 0.9) == 0.75
    assert best_threshold(CASES, ts, 0.001, 0.01, 0.8) == 0.6
    assert best_threshold(CASES, ts, 0.001, 0.01, 0.95) is None
    assert best_threshold(CASES, [0.9, 0.75], 0.001, 0.01, 0.9) == 0.75
