import pandas as pd


def clean_price(s: pd.Series) -> pd.Series:
    text = s.astype("string").str.replace(r"[^\d.]", "", regex=True)
    return pd.to_numeric(text, errors="coerce").astype("float64")


def normalize_name(s: pd.Series) -> pd.Series:
    return s.astype("string").str.strip().str.lower()
