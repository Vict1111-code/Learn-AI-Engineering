#!/usr/bin/env python3
"""Project 2: the reference must pass check_submission.py, and known mistakes must fail the right checks.

Trains for a few steps only, so the loss limits are loosened here. Full runs were measured by hand and are quoted in the brief.
Usage: python scripts/verify_project2.py [folder with fully trained checkpoints]
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "content/ai-engineering/phase-2-deep-learning/p2-character-language-model/project"
SAMPLE = '''import argparse
from lm import load_model, sample
p = argparse.ArgumentParser()
for name, kind in (("checkpoint", str), ("prompt", str), ("n", int), ("temperature", float), ("seed", int)):
    p.add_argument("--" + name, type=kind)
a = p.parse_args()
print(sample(load_model(a.checkpoint), a.prompt, a.n, a.temperature, a.seed))
'''
REF = (P / "reference/reference.py").read_text()
CASES = {
    "reference": ("", "", set()),
    "attention without a mask": ("is_causal=True", "is_causal=False",
                                 {"transformer: does not look at later characters", "transformer: accepts short texts"}),
    "seed not used": ("    torch.manual_seed(seed)\n    g = torch.Generator().manual_seed(seed)",
                      "    torch.seed()\n    g = torch.Generator().manual_seed(seed)", {"training is repeatable"}),
}
trained = Path(sys.argv[1]) if len(sys.argv) > 1 else None
cache, bad = Path(tempfile.mkdtemp()), 0
for name, (old, new, expected) in CASES.items():
    assert not old or REF.count(old) == 1, name
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for f in (P / "files").iterdir():
            shutil.copy(f, t / f.name)
        if (cache / "data").exists():
            shutil.copytree(cache / "data", t / "data")
        if not trained:
            s = (t / "check_submission.py").read_text()
            s = re.sub(r"LIMITS = \{[^}]*\}", 'LIMITS = {"bigram": 4.0, "mlp": 4.0, "transformer": 4.0}', s)
            (t / "check_submission.py").write_text(s)
        code = REF.replace(old, new) if old else REF
        (t / "lm.py").write_text(code)
        (t / "train.py").write_text(code)
        (t / "sample.py").write_text(SAMPLE)
        for f in ("README.md", "requirements.txt", "report.md", "samples.md"):
            (t / f).write_text("x")
        (t / "runs.jsonl").write_text("{}\n" * 10)
        (t / "test_all.py").write_text("\n".join(f"def test_{i}(): pass" for i in range(12)))
        (t / "checkpoints").mkdir()
        for m, steps in (("bigram", 40), ("mlp", 60), ("transformer", 80)):
            if trained:
                shutil.copy(trained / f"{m}.pt", t / "checkpoints")
            else:
                subprocess.run([sys.executable, "train.py", "--model", m, "--steps", str(steps), "--out", f"checkpoints/{m}.pt"], cwd=t, check=True, capture_output=True)
        out = subprocess.run([sys.executable, "-W", "ignore", "check_submission.py"], cwd=t, capture_output=True, text=True).stdout
        failed = {r["check"] for r in json.loads((t / "check_report.json").read_text())["results"] if not r["passed"]}
        if not (cache / "data").exists():
            shutil.copytree(t / "data", cache / "data")
        ok = failed - {"each model is better than the one before"} == expected
        bad += not ok
        print(("ok  " if ok else "BAD ") + f"{name}: failed checks {sorted(failed)}" + ("" if ok else f"\nexpected {sorted(expected)}\n{out}"), flush=True)
sys.exit(bool(bad))
