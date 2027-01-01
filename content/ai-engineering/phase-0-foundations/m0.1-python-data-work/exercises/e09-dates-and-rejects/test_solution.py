import numpy as np
import pandas as pd
import pytest
from solution import split_by_date


def raw():
    return pd.DataFrame({
        "order_id": [101, 102, 103, 104, 105, 106, 107],
        "date": ["05/03/2026", " 17/03/2026 ", "2026-03-09", "31/02/2026", "", None, "   "],
        "amount": [1200, 850, 400, 990, 300, 150, 75],
    }, index=[10, 11, 12, 13, 14, 15, 16])


def test_good_rows_are_real_dates():
    good, _ = split_by_date(raw())
    assert good.index.tolist() == [10, 11]
    assert pd.api.types.is_datetime64_any_dtype(good["date"])
    assert good["date"].dt.strftime("%Y-%m-%d").tolist() == ["2026-03-05", "2026-03-17"]
    assert good["amount"].tolist() == [1200, 850]


def test_rejected_rows_keep_their_labels_and_get_a_reason():
    _, rejected = split_by_date(raw())
    assert rejected.index.tolist() == [12, 13, 14, 15, 16]
    assert rejected["reason"].tolist() == [
        "bad date: 2026-03-09", "bad date: 31/02/2026", "missing date", "missing date", "missing date"]
    assert rejected.loc[12, "date"] == "2026-03-09"          # the raw value is kept as it came


def test_no_row_is_lost_or_counted_twice():
    df = raw()
    good, rejected = split_by_date(df)
    assert len(good) + len(rejected) == len(df)
    assert set(good.index).isdisjoint(rejected.index)


def test_input_is_not_changed():
    df = raw()
    before = df.copy()
    split_by_date(df)
    pd.testing.assert_frame_equal(df, before)


def test_nan_and_another_column_name():
    df = pd.DataFrame({"sold_on": ["01/01/2026", np.nan], "qty": [1, 2]})
    good, rejected = split_by_date(df, column="sold_on")
    assert len(good) == 1 and rejected["reason"].tolist() == ["missing date"]


def test_all_good_and_all_bad():
    good, rejected = split_by_date(pd.DataFrame({"date": ["01/02/2026", "28/02/2026"]}))
    assert len(good) == 2 and len(rejected) == 0 and "reason" in rejected.columns
    good, rejected = split_by_date(pd.DataFrame({"date": ["soon", "13/13/2026"]}))
    assert len(good) == 0 and rejected["reason"].tolist() == ["bad date: soon", "bad date: 13/13/2026"]


def test_missing_column():
    with pytest.raises(KeyError):
        split_by_date(pd.DataFrame({"when": ["01/01/2026"]}))
