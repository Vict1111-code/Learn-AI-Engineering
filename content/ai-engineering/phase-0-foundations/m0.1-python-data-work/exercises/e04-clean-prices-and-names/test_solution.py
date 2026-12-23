import pandas as pd
from solution import clean_price, normalize_name


def test_clean_price_symbols_spaces_and_garbage():
    raw = pd.Series(["₦1,200.50", " 900 ", "n/a", "1200"], index=[10, 11, 12, 13])
    got = clean_price(raw)
    assert got.dtype == "float64"
    assert list(got.index) == [10, 11, 12, 13]
    assert got.iloc[0] == 1200.5 and got.iloc[1] == 900.0
    assert pd.isna(got.iloc[2]) and got.iloc[3] == 1200.0


def test_clean_price_does_not_mutate():
    raw = pd.Series(["₦1,200"])
    clean_price(raw)
    assert raw.iloc[0] == "₦1,200"


def test_clean_price_handles_missing_input():
    got = clean_price(pd.Series([None, "5"]))
    assert pd.isna(got.iloc[0]) and got.iloc[1] == 5.0


def test_normalize_name_merges_variants():
    got = normalize_name(pd.Series(["Ngozi", "ngozi ", "NGOZI"]))
    assert got.nunique() == 1 and got.iloc[0] == "ngozi"


def test_normalize_name_keeps_missing():
    got = normalize_name(pd.Series(["Ada", None]))
    assert pd.isna(got.iloc[1])
