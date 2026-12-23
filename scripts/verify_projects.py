#!/usr/bin/env python3
"""Check supplied project files: the reference solution must pass check_submission.py, and known mistakes must fail it.

Usage: python scripts/verify_projects.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "content/ai-engineering/phase-1-classical-ml/p1-tabular-predictor/project"
REF = (P / "reference/reference.py").read_text()
LEAK = REF.replace("test, score = predict_test(df)", 'test, score = predict_test(df, extra=["reminders_sent"])')
# ranks every row against the whole file, test months included
PEEK = REF.replace('df = clean(pd.read_csv(a.data))', 'df = clean(pd.read_csv(a.data))\n    df["days_since_last_payment"] = df["days_since_last_payment"].rank(pct=True) * 60')
RAW = REF.replace('df = df.sort_values("row_id").drop_duplicates(KEY)\n', "")
CASES = {"reference": (REF, set()), "leaky column": (LEAK, {"not suspiciously good", "no leakage from the test months"}),
         "statistics from the whole file": (PEEK, {"November scores do not depend on December"}),
         "duplicates kept": (RAW, {"train.py runs and writes valid predictions"})}


def run(train: str) -> tuple[set[str], str]:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for f in (P / "files").iterdir():
            shutil.copy(f, t / f.name)
        for f in ("README.md", "requirements.txt", "report.md", "MODEL_CARD.md"):
            (t / f).write_text("x")
        (t / "runs.jsonl").write_text("{}\n" * 8)
        (t / "tests").mkdir()
        (t / "tests/test_all.py").write_text("\n".join(f"def test_{i}(): pass" for i in range(12)))
        (t / "train.py").write_text(train)
        r = subprocess.run([sys.executable, "-W", "ignore", "check_submission.py"], cwd=t, capture_output=True, text=True)
        report = json.loads((t / "check_report.json").read_text())
        return {x["check"] for x in report["results"] if not x["passed"]}, r.stdout


bad = 0
for name, (code, expected) in CASES.items():
    assert name == "reference" or code != REF, name
    failed, out = run(code)
    ok = failed == expected
    bad += not ok
    print(("ok  " if ok else "BAD ") + f"{name}: failed checks {sorted(failed)}" + ("" if ok else f", expected {sorted(expected)}\n{out}"))
sys.exit(bool(bad))
