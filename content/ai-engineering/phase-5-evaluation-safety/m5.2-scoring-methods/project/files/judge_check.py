"""Check your judge and your report.

    python judge_check.py            # run in the folder with judge.py, report.json and judge_data/

It imports judge(case) from judge.py and calls it on every dev, test and production answer, passing only
id, question, reference and answer (never the label). It recomputes the judge's rates and the corrected
production pass rate, and compares them with report.json. Results go to check_report.json.
"""
import json
import sys
from pathlib import Path

HERE = Path.cwd()
sys.path.insert(0, str(HERE))
DATA = HERE / "judge_data"
TOL = 0.006
checks = []


def check(name, ok, detail=""):
    checks.append({"check": name, "ok": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))


def load(name):
    return [json.loads(line) for line in (DATA / f"{name}.jsonl").open()]


def rates(labels, votes):
    pos = [v for h, v in zip(labels, votes) if h == 1]
    neg = [v for h, v in zip(labels, votes) if h == 0]
    return sum(pos) / len(pos), neg.count(0) / len(neg)


def close(a, b):
    return isinstance(a, (int, float)) and abs(a - b) <= TOL


def main():
    if not DATA.exists():
        sys.exit("judge_data/ not found: run make_answers.py first")
    try:
        from judge import judge
    except Exception as e:  # noqa: BLE001
        sys.exit(f"could not import judge from judge.py: {e}")

    source = (HERE / "judge.py").read_text()
    test = load("test")
    leaked = [c["id"] for c in test if c["id"] in source or (len(c["answer"]) > 40 and c["answer"] in source)]
    check("judge.py contains no test ids or test answers", not leaked, f"found {leaked[:3]}")

    votes = {}
    bad_output = []
    for name in ("dev", "test", "production"):
        votes[name] = []
        for c in load(name):
            out = judge({k: c[k] for k in ("id", "question", "reference", "answer")})
            if not isinstance(out, dict) or not isinstance(out.get("pass"), bool) or not str(out.get("critique", "")).strip():
                bad_output.append(c["id"])
                out = {"pass": False}
            votes[name].append(int(out["pass"]))
    check("judge returns a dict with a boolean pass and a critique", not bad_output, f"{len(bad_output)} bad, e.g. {bad_output[:3]}")

    dev, prod = load("dev"), load("production")
    dev_tpr, dev_tnr = rates([c["label"] for c in dev], votes["dev"])
    tpr, tnr = rates([c["label"] for c in test], votes["test"])
    check("test TPR is at least 0.85", tpr >= 0.85, f"{tpr:.3f}")
    check("test TNR is at least 0.85", tnr >= 0.85, f"{tnr:.3f}")

    try:
        report = json.loads((HERE / "report.json").read_text())
    except Exception as e:  # noqa: BLE001
        check("report.json is readable JSON", False, str(e))
        return finish()
    check("report.json is readable JSON", True)
    check("report dev rates match", close(report.get("dev", {}).get("tpr"), dev_tpr) and close(report["dev"].get("tnr"), dev_tnr),
          f"expected tpr {dev_tpr:.3f}, tnr {dev_tnr:.3f}")
    want = sorted(c["id"] for c, v in zip(dev, votes["dev"]) if v != c["label"])
    check("report lists every dev disagreement", sorted(report.get("dev_disagreements", [])) == want, f"expected {len(want)} ids")
    check("report test rates match", close(report.get("test", {}).get("tpr"), tpr) and close(report["test"].get("tnr"), tnr),
          f"expected tpr {tpr:.3f}, tnr {tnr:.3f}")

    p = report.get("production", {})
    observed = sum(votes["production"]) / len(prod)
    check("observed production pass rate matches", close(p.get("observed_pass_rate"), observed), f"expected {observed:.3f}")
    corrected = min(1.0, max(0.0, (observed + tnr - 1) / (tpr + tnr - 1))) if tpr + tnr > 1 else None
    check("corrected rate uses the test TPR and TNR", corrected is not None and close(p.get("corrected_pass_rate"), corrected),
          f"expected {corrected}")
    lo, hi = p.get("ci_low"), p.get("ci_high")
    ok = all(isinstance(x, (int, float)) for x in (lo, hi)) and lo < hi and lo <= p.get("corrected_pass_rate", -1) <= hi
    check("interval is given and contains the corrected rate", ok, f"got {lo} to {hi}")
    check("interval is not implausibly narrow", ok and hi - lo >= 0.02, "with 120 labelled test cases expect several points")
    finish()


def finish():
    (HERE / "check_report.json").write_text(json.dumps(checks, indent=2))
    failed = sum(not c["ok"] for c in checks)
    print(f"{failed} problem(s)")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
