import pytest
from solution import gwei, show, to_units


@pytest.mark.parametrize("text, decimals, units", [
    ("25", 6, 25_000_000), ("0.3", 18, 300_000_000_000_000_000), ("1,250.50", 6, 1_250_500_000),
    ("0.000001", 6, 1), ("1", 18, 10**18), ("12.5", 6, 12_500_000), ("007", 6, 7_000_000),
])
def test_amounts_people_type(text, decimals, units):
    assert to_units(text, decimals) == units


@pytest.mark.parametrize("text", ["0.0000001", "-5", "5e3", "", ".", "1.", "abc", "1.2.3", "0", "0.000", " 5", "1,0.5x"])
def test_refused(text):
    with pytest.raises(ValueError):
        to_units(text, 6)


@pytest.mark.parametrize("units, decimals, text", [
    (25_500_000, 6, "25.5"), (25_000_000, 6, "25"), (1, 18, "0.000000000000000001"),
    (10_750_000, 6, "10.75"), (0, 6, "0"), (123_456_789, 6, "123.456789"), (10**18, 18, "1"),
])
def test_show(units, decimals, text):
    assert show(units, decimals) == text


def test_there_and_back():
    for text in ("3.141592", "1000000", "0.5"):
        assert show(to_units(text, 6), 6) == text


def test_huge_amounts_stay_exact():
    assert to_units("123456789.123456789123456789", 18) == 123456789123456789123456789
    assert show(10**30 + 1, 18) == "1000000000000.000000000000000001"


@pytest.mark.parametrize("wei, text", [(30_000_000_000, "30"), (1_500_000_000, "1.5"), (1, "0.000000001"), (0, "0")])
def test_gas_prices_in_gwei(wei, text):
    assert gwei(wei) == text


def test_no_floats_anywhere():
    import inspect
    import solution
    assert "float(" not in inspect.getsource(solution)
