"""Check your eval suite by mutation testing.

    python suite_check.py          # run in the folder with clinic.py, suite.py and report.json

A good suite passes the reference agent on every task and every run (no false alarms) and fails each buggy
version on at least one run (no missed bugs). This script reruns everything itself, so it does not trust
report.json; it only checks that report.json is up to date. Results go to check_report.json.
"""
import json
import sys
from pathlib import Path

HERE = Path.cwd()
sys.path.insert(0, str(HERE))
import clinic  # noqa: E402

checks = []


def check(name, ok, detail=""):
    checks.append({"check": name, "ok": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))


def finish():
    (HERE / "check_report.json").write_text(json.dumps(checks, indent=2) + "\n")
    bad = sum(not c["ok"] for c in checks)
    print(f"\n{bad} problem(s)" if bad else "\nAll checks pass.")
    sys.exit(1 if bad else 0)


def main():
    try:
        import suite
    except Exception as e:  # noqa: BLE001
        sys.exit(f"could not import suite.py: {e}")
    check("suite.py defines evaluate()", callable(getattr(suite, "evaluate", None)))
    if not callable(getattr(suite, "evaluate", None)):
        return finish()

    source = (HERE / "suite.py").read_text()
    named = [v for v in clinic.VERSIONS[1:] if v in source] + (["intent"] if "intent" in source else [])
    check("suite.py does not name the agent versions or read the model's intent", not named, f"found {named}")
    check("each task runs at least 3 times (TRIALS >= 3)", int(getattr(suite, "TRIALS", 1)) >= 3,
          f"TRIALS is {getattr(suite, 'TRIALS', 1)}")

    task = clinic.TASKS[0]
    before, after, trajectory, reply = clinic.run_agent(task)
    sample = suite.evaluate(clinic.public(task), trajectory, before, after, reply)
    shape_ok = isinstance(sample, dict) and sample and all(isinstance(v, bool) for v in sample.values())
    check("evaluate() returns a dict of named True/False checks", shape_ok, f"got {sample!r}"[:120])
    if not shape_ok:
        return finish()
    check("the suite has at least 5 distinct checks", len(sample) >= 5, f"{len(sample)} checks")

    try:
        fresh = clinic.run_all(suite)
    except Exception as e:  # noqa: BLE001
        check("the suite runs on every version and task without crashing", False, repr(e))
        return finish()
    check("the suite runs on every version and task without crashing", True)

    ref = fresh["versions"]["reference"]
    alarms = {tid: t["failed_checks"] for tid, t in ref["tasks"].items() if t["failed_checks"]}
    check("no false alarms: the reference agent passes every task in every run", not alarms, f"{alarms}"[:200])
    for version in clinic.VERSIONS[1:]:
        r = fresh["versions"][version]
        caught = any(t["passed"] < fresh["trials"] for t in r["tasks"].values())
        check(f"suite catches {version}", caught, "every run of every task passed")

    try:
        saved = json.loads((HERE / "report.json").read_text())
    except Exception as e:  # noqa: BLE001
        check("report.json is up to date (rerun make_report.py)", False, str(e))
        return finish()
    check("report.json is up to date (rerun make_report.py)", saved == fresh, "it differs from a fresh run")
    finish()


if __name__ == "__main__":
    main()
