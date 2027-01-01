import pytest
from solution import copies_that_fit, failed_targets, monthly_bill, ratios, reduction

BEFORE = {"yo": 6997, "ig": 4691, "ha": 4624, "pcm": 3064, "wiki": 91045, "en": 2300}
AFTER = {"yo": 2089, "ig": 1850, "ha": 2335, "pcm": 2136, "wiki": 97965, "en": 2400}
TARGETS = {"yo": 50, "ig": 40, "ha": 35, "pcm": 0.1, "wiki": -15}


def test_ratios():
    r = ratios({"en": 1200, "yo": 3000, "ha": 1800})
    assert r == {"en": 1.0, "yo": 2.5, "ha": 1.5}
    assert ratios({"yo": 10, "ha": 5}, base="ha")["yo"] == 2.0
    with pytest.raises(KeyError):
        ratios({"yo": 10})
    with pytest.raises(ValueError):
        ratios({"en": 0, "yo": 1})


def test_monthly_bill():
    bill = monthly_bill({"en": 1200, "yo": 3000}, requests=50_000, price_per_million=0.5)
    assert bill["en"] == pytest.approx(30.0) and bill["yo"] == pytest.approx(75.0)
    assert monthly_bill({}, 10, 1.0) == {}


def test_copies_that_fit():
    fit = copies_that_fit({"en": 1200, "yo": 3000}, context=8000, reserve=1000)
    assert fit == {"en": 5, "yo": 2}
    assert copies_that_fit({"yo": 9000}, 8000, 0) == {"yo": 0}
    with pytest.raises(ValueError):
        copies_that_fit({"en": 1}, 1000, 1000)


def test_reduction_from_the_project_table():
    saved = reduction(BEFORE, AFTER)
    assert saved["yo"] == 70.1 and saved["ig"] == 60.6 and saved["ha"] == 49.5
    assert saved["pcm"] == 30.3 and saved["wiki"] == -7.6
    assert reduction({"yo": 10}, {"ha": 5}) == {}


def test_all_targets_met():
    assert failed_targets(BEFORE, AFTER, TARGETS) == []


def test_missed_and_missing_targets():
    worse = dict(AFTER, wiki=110000, ig=3000)
    assert failed_targets(BEFORE, worse, TARGETS) == ["ig", "wiki"]
    assert failed_targets(BEFORE, AFTER, {"tiv": 10, "yo": 80}) == ["tiv", "yo"]
