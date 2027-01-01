from solution import rate, requests_needed, verdict, z_score


def test_rate():
    assert rate((12, 600)) == 0.02
    assert rate((0, 0)) == 0.0


def test_z_score():
    assert z_score((57, 11400), (12, 600)) == 4.74
    assert z_score((6, 1140), (2, 60)) == 2.6
    assert z_score((10, 1000), (10, 1000)) == 0.0
    assert z_score((0, 1000), (0, 50)) == 0.0
    assert z_score((5, 1000), (0, 0)) == 0.0
    assert z_score((20, 1000), (5, 1000)) < 0


def test_verdict_waits_for_traffic():
    assert verdict((6, 1140), (2, 60)) == "hold"


def test_verdict_rolls_back_a_real_gap():
    assert verdict((57, 11400), (12, 600)) == "rollback"


def test_verdict_promotes_a_small_gap():
    assert verdict((57, 11400), (6, 600)) == "promote"
    assert verdict((57, 11400), (0, 600)) == "promote"


def test_verdict_holds_a_big_but_uncertain_gap():
    assert verdict((1, 200), (14, 600)) == "hold"
    assert verdict((1, 200), (14, 600), z_needed=1.5) == "rollback"


def test_requests_needed():
    assert requests_needed(0.005, 0.01) == 792
    assert requests_needed(0.005, 0.02) == 296
    assert requests_needed(0.005, 0.01, z=3.0) > requests_needed(0.005, 0.01)
