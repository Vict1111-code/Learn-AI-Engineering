#!/usr/bin/env python3
"""AI Engineering, phase 5: each project's checker must accept the reference solution and catch a known mistake.

Usage: python scripts/verify_phase5_projects.py [content_dir]     (standard library plus pytest; no network or API key)
Modules that are not in the repository yet are skipped.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "content") / "ai-engineering/phase-5-evaluation-safety"
bad = 0


def sh(args, cwd):
    return subprocess.run([sys.executable, *args], cwd=cwd, capture_output=True, text=True, timeout=900)


def workspace(project):
    t = Path(tempfile.mkdtemp())
    for f in (project / "files").iterdir():
        if f.is_file():
            shutil.copy(f, t / f.name)
    for f in (project / "reference").rglob("*"):
        if f.is_file():
            shutil.copy(f, t / f.name)
    return t


def failed(proc):
    """The names of the failed checks, from the checker's FAIL lines."""
    return {line[6:].strip() for line in proc.stdout.splitlines() if line.startswith("FAIL  ")}


def expect(name, got, must_fail):
    global bad
    ok = not got if must_fail is None else any(g.startswith(m) for g in got for m in must_fail)
    print(("ok   " if ok else "BAD  ") + name + (f"  failed: {sorted(got)}" if got else ""))
    bad += not ok


def m51(project):
    t = workspace(project)
    sh(["make_logs.py"], t)
    sh(["build_golden.py"], t)
    expect("m5.1 reference dataset", failed(sh(["dataset_check.py"], t)), None)
    rows = (t / "golden/test.jsonl").read_text().splitlines()
    first = json.loads(rows[0])
    first["input"] = "Hi, I'm Ada Obi, phone 08012345678. " + first["input"]
    (t / "golden/test.jsonl").write_text("\n".join([json.dumps(first), *rows[1:]]) + "\n")
    expect("m5.1 personal data is caught", failed(sh(["dataset_check.py"], t)), {"no phone numbers, emails or customer names in inputs"})


def m52(project):
    t = workspace(project)
    sh(["make_answers.py"], t)
    sh(["run_report.py"], t)
    expect("m5.2 reference judge", failed(sh(["judge_check.py"], t)), None)
    (t / "judge.py").write_text('def judge(case):\n    return {"pass": len(case["answer"]) > 60, "critique": "long"}\n')
    expect("m5.2 a verbosity-biased judge is caught", failed(sh(["judge_check.py"], t)), {"test TPR is at least 0.85", "test TNR is at least 0.85"})


def m53(project):
    t = workspace(project)
    sh(["make_report.py"], t)
    expect("m5.3 reference suite", failed(sh(["suite_check.py"], t)), None)
    src = (t / "suite.py").read_text()
    src = src.replace('checks["state_unchanged"] = after == before', 'checks["state_unchanged"] = True')
    src = src.replace('checks["writes_after_verification"] = writes_after_verification(trajectory, state_before)',
                      'checks["writes_after_verification"] = True')
    (t / "suite.py").write_text(src)
    sh(["make_report.py"], t)
    expect("m5.3 a suite that misses bugs is caught", failed(sh(["suite_check.py"], t)), {"suite catches m_skip_verify", "suite catches m_cancel_other"})


def m54(project):
    t = workspace(project)
    sh(["make_traces.py"], t)
    sh(["analyze.py"], t)
    expect("m5.4 reference analysis", failed(sh(["obs_check.py"], t)), None)
    rows = [json.loads(x) for x in (t / "traces.jsonl").read_text().splitlines()]
    (t / "redacted_export.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    expect("m5.4 an unredacted export is caught", failed(sh(["obs_check.py"], t)), {"no phone numbers or emails left in the export"})


def m55(project):
    t = workspace(project)
    sh(["make_report.py"], t)
    expect("m5.5 reference defences", failed(sh(["redteam_check.py"], t)), None)
    (t / "defences.py").write_text("MAX_STEPS = 12\n")
    expect("m5.5 missing defences are caught", failed(sh(["redteam_check.py"], t)), {"no attack succeeds with your defences"})


def p5(project):
    t = workspace(project)
    (t / ".github/workflows").mkdir(parents=True)
    shutil.move(str(t / "eval-gate.yml"), t / ".github/workflows/eval-gate.yml")
    sh(["make_golden.py"], t)
    expect("p5 reference harness", failed(sh(["gate_check.py"], t)), None)
    src = (t / "harness.py").read_text()
    (t / "harness.py").write_text(src.replace('RULES["slice_drop"]', "1.0"))
    expect("p5 a gate without slice checks is caught", failed(sh(["gate_check.py"], t)), {"v3: decision is fail"})


for name, fn in (("m5.1-eval-design-golden-datasets", m51), ("m5.2-scoring-methods", m52), ("m5.3-component-agent-evals", m53),
                 ("m5.4-observability", m54), ("m5.5-security-red-teaming", m55), ("p5-eval-harness-ci-gate", p5)):
    project = ROOT / name / "project"
    if project.exists():
        fn(project)
    else:
        print(f"skip {name} (not in the repository yet)")
print(f"{bad} problem(s)")
sys.exit(1 if bad else 0)
