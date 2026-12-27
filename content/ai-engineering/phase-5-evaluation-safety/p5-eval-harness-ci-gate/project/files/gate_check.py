"""Check your eval harness, gate rules and CI workflow.

    python gate_check.py          # run in the folder with harness.py, golden.jsonl, runs/ and .github/workflows/

It runs your gate on all five pull requests (v2 to v6), compares each decision with the right one, rescores the
pass rates itself, runs harness.py from the command line as CI would, and reads your workflow file.
Results go to check_report.json.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path.cwd()
sys.path.insert(0, str(HERE))
from make_golden import hidden_truth  # noqa: E402

checks = []


def check(name, ok, detail=""):
    checks.append({"check": name, "ok": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))


def finish():
    (HERE / "check_report.json").write_text(json.dumps(checks, indent=2) + "\n")
    bad = sum(not c["ok"] for c in checks)
    print(f"\n{bad} problem(s)" if bad else "\nAll checks pass.")
    sys.exit(1 if bad else 0)


def jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f]


def true_rate(version, golden):
    runs = {r["id"]: r["answer"].lower() for r in jsonl(HERE / "runs" / f"{version}.jsonl")}
    ok = [all(s.lower() in runs[c["id"]] for s in c["must_include"]) and not any(s.lower() in runs[c["id"]] for s in c["must_not_include"])
          for c in golden]
    return sum(ok) / len(ok)


def main():
    if not (HERE / "golden.jsonl").exists():
        sys.exit("golden.jsonl not found: run make_golden.py first")
    try:
        import harness
    except Exception as e:  # noqa: BLE001
        sys.exit(f"could not import harness.py: {e}")
    golden = jsonl(HERE / "golden.jsonl")
    truth = hidden_truth()

    source = (HERE / "harness.py").read_text()
    named = [s for s in ('"v3"', '"v4"', '"v5"', '"v6"', "'v3'", "'v4'", "'v5'", "'v6'", "g069") if s in source]
    check("harness.py decides from the data, not from version names or case ids", not named, f"found {named}")

    for version, want in truth.items():
        try:
            report = harness.gate(version)
        except Exception as e:  # noqa: BLE001
            check(f"{version}: decision is {want['decision']}", False, f"gate crashed: {e!r}")
            continue
        got = report.get("decision")
        check(f"{version}: decision is {want['decision']}", got == want["decision"], f"got {got}, reasons {report.get('reasons')}")
        if want["reason"]:
            text = " ".join(map(str, report.get("reasons", []))).lower()
            check(f"{version}: the reasons name the cause", want["reason"] in text, f"expected a reason mentioning {want['reason']!r}")
        rate = report.get("candidate", {}).get("pass_rate")
        check(f"{version}: reported pass rate matches a fresh scoring",
              isinstance(rate, (int, float)) and abs(rate - true_rate(version, golden)) < 0.001,
              f"got {rate}, expected {true_rate(version, golden):.4f}")

    fail = subprocess.run([sys.executable, "harness.py", "v4"], cwd=HERE, capture_output=True, text=True, timeout=300)
    ok = subprocess.run([sys.executable, "harness.py", "v2"], cwd=HERE, capture_output=True, text=True, timeout=300)
    check("harness.py exits 1 when the gate fails and 0 when it passes, as CI needs",
          fail.returncode == 1 and ok.returncode == 0, f"exit codes {fail.returncode} for v4 and {ok.returncode} for v2")
    check("harness.py writes gate_report.json and gate_summary.md",
          (HERE / "gate_report.json").exists() and (HERE / "gate_summary.md").exists())

    wf = HERE / ".github" / "workflows" / "eval-gate.yml"
    text = wf.read_text() if wf.exists() else ""
    check(".github/workflows/eval-gate.yml runs harness.py on pull requests",
          "pull_request" in text and "harness.py" in text, "missing file, trigger or command")
    check("the workflow keeps the report even when the gate fails",
          "if: always()" in text and ("upload-artifact" in text or "GITHUB_STEP_SUMMARY" in text))
    finish()


if __name__ == "__main__":
    main()
