import pytest

from solution import fit_line, forecast_month, pearson

# Lumen's model spend (synthetic), dollars per day, for the first 10 days of a 31-day month
LUMEN = [40, 42, 45, 44, 48, 51, 50, 55, 57, 60]


def test_a_perfect_line():
    assert fit_line([3, 5, 7, 9]) == (2.0, 3.0)
    assert pearson([3, 5, 7, 9]) == pytest.approx(1.0)
    assert pearson([9, 7, 5, 3]) == pytest.approx(-1.0)


def test_flat_spend_has_no_trend():
    assert fit_line([12, 12, 12]) == (0.0, 12.0)
    assert pearson([12, 12, 12]) == 0.0


def test_lumen_is_growing():
    slope, intercept = fit_line(LUMEN)
    assert round(slope, 4) == 2.1576 and round(intercept, 4) == 39.4909
    assert round(pearson(LUMEN), 4) == 0.9828


def test_forecast_uses_the_trend():
    f = forecast_month(LUMEN, 31, budget=2000)
    assert f == {"slope": 2.1576, "intercept": 39.4909, "r": 0.9828,
                 "projected_total": 2227.49, "over_budget": True}
    # the old method (average times 31) said 1525 dollars and no problem
    assert round(sum(LUMEN) / 10 * 31) == 1525


def test_a_falling_trend_never_goes_below_zero():
    f = forecast_month([30, 20, 10], 6, budget=100)
    assert f["slope"] == -10.0
    assert f["projected_total"] == 60.0 and not f["over_budget"]


def test_the_last_day_of_the_month():
    f = forecast_month([5, 6, 7], 3, budget=17)
    assert f["projected_total"] == 18.0 and f["over_budget"]


def test_bad_input():
    with pytest.raises(ValueError):
        fit_line([10])
    with pytest.raises(ValueError):
        pearson([])
    with pytest.raises(ValueError):
        forecast_month([1, 2, 3], 2, budget=10)
