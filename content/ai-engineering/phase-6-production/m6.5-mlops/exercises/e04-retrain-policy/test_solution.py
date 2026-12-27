from solution import first_alarm, should_retrain


def h(week, oov, psi, acc, labelled=400):
    return {"week": week, "oov_rate": oov, "psi": psi, "accuracy": acc, "labelled": labelled}


HISTORY = [h(5, 0.0, 0.01, 0.83), h(6, 0.0, 0.00, 0.84), h(7, 0.076, 0.03, None, 0)]


def test_drift_seen_before_labels():
    assert first_alarm(HISTORY) == 7
    assert should_retrain(HISTORY, 7, 3) == (False, "no reason")       # week 7 has no labels yet


def test_retrain_when_labels_show_it():
    hist = HISTORY[:2] + [h(7, 0.076, 0.03, 0.64)]
    assert should_retrain(hist, 8, 3) == (True, "accuracy below floor")
    hist = HISTORY[:2] + [h(7, 0.076, 0.03, 0.80)]
    assert should_retrain(hist, 8, 3) == (True, "labelled data drifted")
    assert should_retrain(hist, 8, 7) == (False, "cooldown")


def test_other_cases():
    assert should_retrain([h(3, 0.0, 0.0, None, 0)], 4, None) == (False, "no labels yet")
    assert should_retrain([h(3, 0.0, 0.0, 0.9, 150)], 4, None) == (False, "no labels yet")
    assert should_retrain(HISTORY[:2], 9, 3, schedule=4) == (True, "scheduled")
    assert should_retrain(HISTORY[:2], 6, 3, schedule=4) == (False, "no reason")
    assert should_retrain(HISTORY[:2], 6, None, schedule=4) == (True, "scheduled")
    assert first_alarm(HISTORY[:2]) is None
    assert first_alarm([h(4, 0.0, 0.3, 0.8)]) == 4
