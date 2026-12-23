#!/usr/bin/env python3
"""AI Cybersecurity, module 4 project: the reference must pass self_check.py, and known mistakes must be found.

Usage: python scripts/verify_review_project.py      (needs git and pytest)
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "content/ai-cybersecurity/phase-2-security/cy04-security-basics/project"
S = "scan_report.py"


def swap(file, old, new):
    def change(t):
        text = (t / file).read_text()
        assert text.count(old) >= 1, (file, old[:60])
        (t / file).write_text(text.replace(old, new, 1))
    return change


def model(edit):
    def change(t):
        m = json.loads((t / "model.json").read_text())
        edit(m)
        (t / "model.json").write_text(json.dumps(m))
    return change


CASES = {   # name: (the mistake, words that must appear in the failed checks)
    # the program
    "a guess is shown as knowledge": (swap(S, '"unknown") + "?"', '"unknown")'), "new, gone and changed"),
    "closed ports count as open": (swap(S, 'state.get("state") == "open"', "True"), "new, gone and changed"),
    "ports sorted as text": (swap(S, "int(number)", "number"), "new, gone and changed"),
    "addresses sorted as text": (swap(S, "ip_address(address).version, ip_address(address), int(number)", "4, address, int(number)"), "new, gone and changed"),
    "local time": (swap(S, "timezone.utc)", "timezone(__import__('datetime').timedelta(hours=3)))"), "new, gone and changed"),
    "updates are not noticed": (swap(S, "elif before[key] != after[key]:", "elif False:"), "new, gone and changed"),
    "excluded is forgotten": (swap(S, 'if inside(ip, permission["excluded"]):', "if False:"), "without permission"),
    "ports of a refused computer": (swap(S, "if key[0] not in refused}", "}"), "without permission"),
    "days are not checked": (swap(S, 'if not date.fromisoformat(permission["first_day"])', 'if False and not date.fromisoformat(permission["first_day"])'), "without permission"),
    "always exit code 0": (swap(S, "return 0 if clean_test else 1", "return 0"), "without permission"),
    "names are not cleaned": (swap(S, '"".join(c if c.isprintable() else " " for c in text)', "text"), "cannot write a line"),
    "a gap is ignored": (swap(S, "if key not in permission:", "if False:"), "wrong files"),
    "traceback for a missing file": (swap(S, "except OSError:", "except ZeroDivisionError:"), "wrong files"),
    # the documents
    "public address in the permission": (lambda t: [swap(f, "127.0.0.1", "8.8.8.8")(t) for f in ("permission.json", "permission.md")], "private networks"),
    "letter and data differ": (swap("permission.json", "2027-01-15", "2027-01-16"), "the same in words"),
    "scan on another day": (swap("permission.json", "2027-01-11", "2027-01-13"), "inside your own permission"),
    "scan changed after the receipt": (swap("scans/during.xml", "CUPS", "Cups"), "RECEIPT"),
    "only 1,000 ports": (swap("scans/before.xml", " -p-", ""), "can be compared"),
    "site was never started": (lambda t: shutil.copy(t / "scans/before.xml", t / "scans/during.xml"), "can be seen"),
    "a port is not explained": (swap("scan-report.md", "| 631 |", "| ? |"), "explains every port"),
    "nine threats": (model(lambda m: m.update(threats=m["threats"][:9])), "at least 10"),
    "threats in the wrong order": (model(lambda m: m["threats"].reverse()), "order of the risk"),
    "only hackers": (model(lambda m: [t.update(source="outsider") for t in m["threats"]]), "not only hackers"),
    "slogan and not a threat": (model(lambda m: m["threats"][0].update(threat="Hackers attack us")), "at least 10"),
    "an open arrow without a threat": (model(lambda m: [t.update(where="notes.db") for t in m["threats"] if "USB" in t["where"]]), "unprotected arrow"),
    "a lonely box": (model(lambda m: m["zones"].update(printer="clinic")), "stands alone"),
    "technical words for Mrs. Bello": (swap("summary.md", "the site waits", "the HTTP endpoint waits"), "not one technical word"),
    "a password in the report": (swap("clinic.md", "Good news.", "Good news, password=goats1234."), "no secrets"),
}


def run(change=None, commits=10):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        shutil.copytree(P / "reference", t, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        for f in (P / "files").iterdir():
            if f.is_file():
                shutil.copy(f, t)
        if change:
            change(t)
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run([*git, "init", "-q"], cwd=t, check=True)
        for i in range(commits):
            (t / "diary.txt").write_text(f"{i}")
            subprocess.run([*git, "add", "."], cwd=t, check=True)
            subprocess.run([*git, "commit", "-qm", f"Step {i}"], cwd=t, check=True)
        r = subprocess.run([sys.executable, "self_check.py"], cwd=t, capture_output=True, text=True, timeout=300)
        failed = [ln[6:] for ln in r.stdout.splitlines() if ln.startswith("FAIL")]
        assert (r.returncode == 0) == (not failed) and "checks passed" in r.stdout, r.stdout + r.stderr
        return failed, r.stdout


bad = 0
failed, out = run()
print("ok  reference" if not failed else "BAD reference\n" + out)
bad += bool(failed)
for line in ("Open ports now: 10", "192.168.1.10     excluded", "192.168.1.20     not in the permission", "(exit code 1)"):      # what the grader is told
    if line not in out:
        bad += 1
        print("BAD the clinic's result is missing:", line)
for name, (change, want) in CASES.items():
    failed, out = run(change)
    ok = any(want in f for f in failed)
    bad += not ok
    print(("ok  " if ok else "BAD ") + f"{name}: {[f[:70] for f in failed]}" + ("" if ok else "\n" + out))
failed, _ = run(commits=4)
ok = len(failed) == 1 and "10 commits" in failed[0]
bad += not ok
print(("ok  " if ok else "BAD ") + f"four commits only: {failed}")
print(f"{len(CASES) + 1} planted mistakes, {bad} problems")
sys.exit(bool(bad))
