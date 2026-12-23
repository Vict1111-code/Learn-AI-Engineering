"""Run this in your project folder before you submit. It needs make_data.py beside it, and takes a minute or two.

    python check_submission.py

It runs your train.py, so train.py must accept:
    python train.py --data solar_payments.csv --out predictions.csv
and write one row per customer and month for November and December 2025, with the columns row_id and score
(a higher score means a payment is more likely to be missed).

Results are printed and saved to check_report.json. Commit that file. Do not edit this script.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from make_data import build, fingerprint

DATA_VERSION = "146b8c5843ea"
REFERENCE_AP, MIN_SHARE = 0.597, 0.97
TARGET, TEST_FROM = "missed_next_payment", "2025-11"
VISITS, COST, SAVED, WORKS = 150, 2000, 18000, 0.35
FILES = ["README.md", "requirements.txt", "report.md", "MODEL_CARD.md", "runs.jsonl", "train.py"]

results = []


def check(name, ok, detail=""):
    results.append({"check": name, "passed": bool(ok), "detail": str(detail)})
    print(("PASS  " if ok else "FAIL  ") + name + (f": {detail}" if detail else ""))
    return bool(ok)


def run_training(data, folder, name):
    data_path, out = folder / f"{name}.csv", folder / f"{name}_predictions.csv"
    data.to_csv(data_path, index=False, float_format="%.0f", lineterminator="\n")
    done = subprocess.run([sys.executable, "train.py", "--data", str(data_path), "--out", str(out)],
                          capture_output=True, text=True, timeout=900)
    if done.returncode != 0 or not out.exists():
        raise RuntimeError((done.stderr or "train.py did not write the output file").strip()[-600:])
    return pd.read_csv(out)


def joined(pred, data):
    """One score per customer and month, whichever copy of a duplicated row was kept."""
    if list(pred.columns) != ["row_id", "score"]:
        raise ValueError(f"columns must be row_id and score, got {list(pred.columns)}")
    if not np.isfinite(pred["score"]).all():
        raise ValueError("some scores are missing or infinite")
    test = data[data["snapshot_month"] >= TEST_FROM]
    got = pred.merge(test, on="row_id", how="left", validate="one_to_one")
    if got["customer_id"].isna().any():
        raise ValueError("predictions contain rows that are not in November or December")
    keys = ["customer_id", "snapshot_month"]
    if got.duplicated(keys).any():
        raise ValueError("the same customer and month appears twice: remove duplicated rows")
    want = len(test.drop_duplicates(keys))
    if len(got) != want:
        raise ValueError(f"expected {want} predictions, got {len(got)}")
    return got.sort_values(keys).reset_index(drop=True)


def naira_per_month(got):
    hits = [g.nlargest(VISITS, "score")[TARGET].sum() for _, g in got.groupby("snapshot_month")]
    return float(np.mean([h * WORKS * SAVED - VISITS * COST for h in hits]))


def main():
    missing = [f for f in FILES if not Path(f).exists()]
    check("required files", not missing, "missing: " + ", ".join(missing) if missing else "")
    tests = [t for f in Path(".").rglob("test_*.py") if ".venv" not in f.parts and "venv" not in f.parts
             for t in re.findall(r"^\s*(?:async )?def (test_\w+)", f.read_text(encoding="utf-8"), re.M)]
    check("at least 12 tests", len(tests) >= 12, f"found {len(tests)}")
    if Path("runs.jsonl").exists():
        runs = [line for line in Path("runs.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        check("at least 8 logged runs", len(runs) >= 8, f"found {len(runs)}")

    data = build()
    if not check("data version", fingerprint(data) == DATA_VERSION, fingerprint(data)):
        print("      Your numpy or pandas creates different data. Install the versions named in the brief and try again.")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            first = joined(run_training(data, tmp, "first"), data)
            ap = average_precision_score(first[TARGET], first["score"])
            need = REFERENCE_AP * MIN_SHARE
            check("score close to the reference", ap >= need, f"average precision {ap:.3f}, needed {need:.3f}, reference {REFERENCE_AP}")
            check("not suspiciously good", ap < 0.70, "" if ap < 0.70 else "this is far above what honest features allow: look for a leak")
            print(f"      visiting the {VISITS} riskiest customers each month is worth {naira_per_month(first):,.0f} naira a month")
            again = joined(run_training(data, tmp, "again"), data)
            check("the same data gives the same predictions", np.allclose(first["score"], again["score"], atol=1e-9))

            # Nothing known only after the test months may change a prediction.
            future = data.copy()
            late = future["snapshot_month"] >= TEST_FROM
            future.loc[late, TARGET] = 1 - future.loc[late, TARGET]
            future.loc[late, "reminders_sent"] = 7
            changed = joined(run_training(future, tmp, "future"), data.assign(**{TARGET: future[TARGET]}))
            check("no leakage from the test months", np.allclose(first["score"], changed["score"], atol=1e-9),
                  "" if np.allclose(first["score"], changed["score"], atol=1e-9) else "predictions changed when only test-month outcomes changed")

            # A month of test rows alone must be scored exactly as before: no statistics learned from the test batch.
            nov = data[data["snapshot_month"] <= TEST_FROM]
            part = run_training(nov, tmp, "november").merge(data[["row_id", "customer_id"]], on="row_id")
            both = first[first["snapshot_month"] == TEST_FROM][["customer_id", "score"]].merge(part, on="customer_id", suffixes=("", "_part"))
            check("November scores do not depend on December", len(both) > 0 and np.allclose(both["score"], both["score_part"], atol=1e-9))
    except (RuntimeError, ValueError, KeyError, subprocess.TimeoutExpired) as e:
        check("train.py runs and writes valid predictions", False, e)

    failed = sum(not r["passed"] for r in results)
    Path("check_report.json").write_text(json.dumps({"data_version": DATA_VERSION, "failed": failed, "results": results}, indent=1) + "\n", encoding="utf-8")
    print(f"\n{len(results)} checks, {failed} failed. Saved check_report.json")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
