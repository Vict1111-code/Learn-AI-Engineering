"""Reference solution for Project 1: sets the score that submissions are compared with. Not shown to learners.

Usage: python reference.py --data solar_payments.csv --out predictions.csv   (what check_submission.py calls)
       python reference.py --data solar_payments.csv --numbers               (every number quoted in the brief)
"""
import argparse
import json

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler, TargetEncoder

TARGET, CAP = "missed_next_payment", 150
KEY = ["customer_id", "snapshot_month"]


def clean(df):
    df = df.copy()
    df["region"] = df["region"].str.title()
    df = df.sort_values("row_id").drop_duplicates(KEY)
    ratio = df["last_payment_amount"] / df["monthly_fee_naira"]
    df.loc[ratio > 10, "last_payment_amount"] /= 100
    return df


def features(df):
    X = pd.DataFrame(index=df.index)
    month = df["snapshot_month"].str[5:].astype(int)
    X["fee_to_income"] = np.log(df["monthly_fee_naira"] / df["declared_income"])
    X["paid_share"] = df["last_payment_amount"] / df["monthly_fee_naira"]
    X["month_sin"], X["month_cos"] = np.sin(2 * np.pi * month / 12), np.cos(2 * np.pi * month / 12)
    X["farmer_lean"] = df["is_farmer"] * month.isin([5, 6, 7])
    X["unanswered_faults"] = df["battery_faults_90d"] * (df["support_calls_90d"] < 2)
    for c in ("missed_last_3", "days_since_last_payment", "top_ups_90d", "battery_faults_90d", "support_calls_90d",
              "months_active", "household_size", "kit_watts", "is_farmer"):
        X[c] = df[c]
    X["agent_id"], X["region"] = df["agent_id"].astype(str), df["region"]
    return X


def pipeline(model):
    num = lambda X: X.select_dtypes("number").columns.tolist()  # noqa: E731
    return make_pipeline(ColumnTransformer([
        ("num", make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), num),
        ("agent", TargetEncoder(target_type="binary", smooth=60, cv=StratifiedKFold(5, shuffle=True, random_state=0)), ["agent_id"]),
        ("region", OneHotEncoder(handle_unknown="ignore"), ["region"]),
    ]), model)


MODELS = {
    "logistic": lambda: LogisticRegression(max_iter=2000),
    "forest": lambda: RandomForestClassifier(300, min_samples_leaf=15, random_state=0, n_jobs=1),
    "boosting": lambda: HistGradientBoostingClassifier(max_iter=150, learning_rate=0.04, max_leaf_nodes=8, min_samples_leaf=60,
                                                       l2_regularization=5, random_state=0, early_stopping=False),
}


def value(df, score):
    """Naira per month from visiting the CAP riskiest customers each month."""
    total = 0
    for _, g in df.assign(score=score).groupby("snapshot_month"):
        hit = g.nlargest(CAP, "score")[TARGET].sum()
        total += hit * 0.35 * 18000 - CAP * 2000
    return total / df["snapshot_month"].nunique()


def precision_at_cap(df, score):
    return float(np.mean([g.nlargest(CAP, "score")[TARGET].mean() for _, g in df.assign(score=score).groupby("snapshot_month")]))


def months(df, first, last):
    return df[df["snapshot_month"].between(first, last)]


def predict_test(df, model="logistic", extra=()):
    past, test = months(df, "2025-01", "2025-10"), months(df, "2025-11", "2025-12")
    build = lambda d: features(d).join(d[list(extra)])  # noqa: E731
    return test, pipeline(MODELS[model]()).fit(build(past), past[TARGET]).predict_proba(build(test))[:, 1]


def numbers(df):
    tr, va = months(df, "2025-01", "2025-08"), months(df, "2025-09", "2025-10")
    te = months(df, "2025-11", "2025-12")
    rule = lambda d: (d["missed_last_3"] + d["days_since_last_payment"] / 1000).to_numpy()  # noqa: E731
    ap = lambda d, s: average_precision_score(d[TARGET], s)  # noqa: E731
    out = {"clean_rows": len(df), "test_rows": len(te), "test_rate": te[TARGET].mean(), "columns": "validation AP, test AP, test precision at 150, naira per month"}
    out["rule"] = [ap(va, rule(va)), ap(te, rule(te)), precision_at_cap(te, rule(te)), value(te, rule(te))]
    for name, make in MODELS.items():
        v = pipeline(make()).fit(features(tr), tr[TARGET]).predict_proba(features(va))[:, 1]
        _, t = predict_test(df, name)
        out[name] = [ap(va, v), ap(te, t), precision_at_cap(te, t), value(te, t)]
    out["with_reminders_sent"] = ap(te, predict_test(df, extra=["reminders_sent"])[1])
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--data", required=True)
    a.add_argument("--out", default="predictions.csv")
    a.add_argument("--numbers", action="store_true")
    a = a.parse_args()
    df = clean(pd.read_csv(a.data))
    if a.numbers:
        print(json.dumps(numbers(df), indent=1, default=float))
        return
    test, score = predict_test(df)
    pd.DataFrame({"row_id": test["row_id"], "score": score}).to_csv(a.out, index=False)


if __name__ == "__main__":
    main()
