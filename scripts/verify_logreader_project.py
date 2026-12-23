#!/usr/bin/env python3
"""AI Cybersecurity, module 2 project: the reference must pass self_check.py, and known mistakes must fail the right checks.

Usage: python scripts/verify_logreader_project.py      (needs git and pytest)
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "content/ai-cybersecurity/phase-1-computers-code-web/cy02-python-basics/project"
CODE, TESTS = (P / "reference/logreader.py").read_text(), (P / "reference/test_logreader.py").read_text()
CASES = {   # name: (text to replace, replacement, words that must appear in the failed checks; None: must pass)
    "reference": ("", "", None),
    "address after the first 'from'": ('.rsplit(" from ", 1)', '.split(" from ")[:2]', "main.log: addresses and numbers"),
    "got in, whatever the order": ('entry["got_in"] = True\n', 'entry["got_in"] = True\n    for a in result:\n        result[a]["got_in"] = result[a]["failed"] >= limit and any(e["address"] == a and e["result"] == "accepted" for e in events)\n', "north.log: GOT IN"),
    "more than 5, not at least 5": ("if failed >= limit and got_in", "if failed > limit and got_in", "north.log: VERDICT"),
    "equal numbers in any order": ("key=lambda row: (-row[1], row[0])", "key=lambda row: -row[1]", "north.log: order"),
    "numbers sorted as text": ("key=lambda row: (-row[1], row[0])", "key=lambda row: (str(row[1]), row[0]), reverse=True", "order"),
    "half lines not counted": ("if len(words) < 2 or words[1] != \"port\":\n        return None", "words = words or ['?']", "main.log"),
    "damaged characters": (', errors="replace"', "", "north.log: the program stopped"),
    "crash on a missing file": ("except FileNotFoundError:", "except IndexError:", "does not exist"),
    "empty file treated as quiet": ('sys.exit(f"\'{arguments[0]}\' is empty. There is nothing to report.")', "return print('Nobody failed')", "an empty file"),
    "report overwritten": ('open(filename, "x"', 'open(filename, "w"', "never overwritten"),
    "every error hidden": ("except FileNotFoundError:", "except Exception:", "every except names"),
}


def run(code: str, commits: int = 8) -> tuple[list[str], str]:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for f in (P / "files").iterdir():
            shutil.copy(f, t)
        for name, text in (("logreader.py", code), ("test_logreader.py", TESTS), ("README.md", "x"), ("findings.md", "x")):
            (t / name).write_text(text)
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run([*git, "init", "-q"], cwd=t, check=True)
        for i in range(commits):
            (t / "README.md").write_text(f"x{i}")
            subprocess.run([*git, "add", "README.md"], cwd=t, check=True)
            subprocess.run([*git, "commit", "-qm", f"Step {i}"], cwd=t, check=True)
        r = subprocess.run([sys.executable, "self_check.py"], cwd=t, capture_output=True, text=True, timeout=400)
        failed = [ln[6:] for ln in r.stdout.splitlines() if ln.startswith("FAIL")]
        assert (r.returncode == 0) == (not failed), r.stdout + r.stderr
        return failed, r.stdout + r.stderr


bad = 0
for name, (old, new, want) in CASES.items():
    assert not old or CODE.count(old) == 1, name
    failed, out = run(CODE.replace(old, new) if old else CODE)
    ok = not failed if want is None else any(want in f for f in failed)
    bad += not ok
    print(("ok  " if ok else "BAD ") + f"{name}: {failed}" + ("" if ok else "\n" + out))
failed, _ = run(CODE, commits=3)
ok = len(failed) == 1 and "8 commits" in failed[0]
bad += not ok
print(("ok  " if ok else "BAD ") + f"three commits only: {failed}")
sys.exit(bool(bad))
