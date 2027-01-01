import pandas as pd


def split_by_date(df: pd.DataFrame, column: str = "date") -> tuple:
    if column not in df.columns:
        raise KeyError(column)
    text = df[column].astype("string").str.strip()
    missing = text.isna() | (text == "")
    parsed = pd.to_datetime(text.where(~missing), format="%d/%m/%Y", errors="coerce")
    ok = parsed.notna()
    good = df[ok].copy()
    good[column] = parsed[ok]
    rejected = df[~ok].copy()
    reason = ("bad date: " + text[~ok].fillna("")).astype(object)
    reason[missing[~ok]] = "missing date"
    rejected["reason"] = reason.astype(str)
    return good, rejected
