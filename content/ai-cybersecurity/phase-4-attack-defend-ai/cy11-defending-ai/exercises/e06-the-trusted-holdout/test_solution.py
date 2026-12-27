from solution import regressed


def test_real_drop():
    assert regressed(0.90, 0.80, 0.02) is True


def test_within_tolerance():
    assert regressed(0.90, 0.89, 0.02) is False


def test_improvement_is_not_regression():
    assert regressed(0.90, 0.95, 0.02) is False
