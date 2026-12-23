"""Checks your log reader before you submit. It says WHAT is wrong, not the answer.

    python3 self_check.py | tee self_check.txt       then commit self_check.txt
"""
import ast
import hashlib
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECTED = {'main.log': {'Lines read': '13671077b66a',
              'Other lines': 'e629fa6598d7',
              'Failed logins': '3346f2bbf6c3',
              'Most tried account': '7e8d1e1ddc6e',
              'Busiest address was active for': '404eee72d33e',
              'addresses and numbers': 'ef8556220130',
              'order of the addresses': 'd391c5b1e7a7',
              'GOT IN column': 'e7bb2f80b1ff',
              'VERDICT column': '59c22c1513e1'},
 'north.log': {'Lines read': 'd59eced1ded0',
               'Other lines': '6b86b273ff34',
               'Failed logins': '76a50887d8f1',
               'Most tried account': '17c37adfa88b',
               'Busiest address was active for': '1c2be5a4a096',
               'addresses and numbers': 'a2f32f7df877',
               'order of the addresses': '8cccd4249985',
               'GOT IN column': 'd87e3420e67c',
               'VERDICT column': '4f4ab3323cbd'},
 'quiet.log': {'Lines read': 'e7f6c011776e',
               'Other lines': '5feceb66ffc8',
               'Failed logins': '5feceb66ffc8',
               'addresses and numbers': '4f53cda18c2b'},
 'big.log': {'Lines read': '4f9f73b34c5b',
             'Other lines': '5feceb66ffc8',
             'Failed logins': 'e0b08ad65f5b',
             'Most tried account': 'e22ad8ed0921',
             'Busiest address was active for': '69b13ac619a8',
             'addresses and numbers': '9d25ab0d5d12',
             'order of the addresses': '5ee68d2401e7',
             'GOT IN column': 'd785bc5ac5ac',
             'VERDICT column': 'a49fa251d929'},
 'csv': 'a814c7fc6235'}
LABELS = ["Lines read", "Other lines", "Failed logins", "Most tried account", "Busiest address was active for"]
passed = total = 0


def say(ok, text):
    global passed, total
    total += 1
    passed += bool(ok)
    print(("PASS  " if ok else "FAIL  ") + text)


def seal(value):
    return hashlib.sha256(" ".join(str(value).split()).encode()).hexdigest()[:12]


def run(*arguments):
    r = subprocess.run([sys.executable, "logreader.py", *arguments], cwd=HERE, capture_output=True, text=True, timeout=60)
    return r.returncode, r.stdout, r.stderr


def facts(output):
    """The report as labels and rows, whatever the spacing is."""
    found = {}
    rows = []
    for ln in output.splitlines():
        label, colon, value = ln.partition(":")
        words = ln.split()
        if colon and label in LABELS:
            found[label] = value
        elif len(words) >= 4 and words[0].count(".") == 3 and words[1].isdigit():
            rows.append((words[0], words[1], words[2], " ".join(words[3:])))
    found["addresses and numbers"] = sorted(r[:2] for r in rows)
    found["order of the addresses"] = [r[0] for r in rows]
    found["GOT IN column"] = sorted((r[0], r[2]) for r in rows)
    found["VERDICT column"] = sorted((r[0], r[3]) for r in rows)
    return found


def main():
    for name in ("logreader.py", "test_logreader.py", "README.md", "findings.md"):
        p = HERE / name
        say(p.exists() and p.stat().st_size > 0, f"{name} is there")
    if not (HERE / "logreader.py").exists():
        return
    subprocess.run([sys.executable, "make_logs.py"], cwd=HERE, check=True, capture_output=True)

    for log in ("main.log", "north.log", "quiet.log", "big.log"):
        start = time.time()
        try:
            code, out, err = run(log)
        except subprocess.TimeoutExpired:
            say(False, f"{log}: stopped after 60 seconds")
            continue
        if code or "Traceback" in err:
            say(False, f"{log}: the program stopped with an error: {(err.strip().splitlines() or ['no message'])[-1]}")
            continue
        got = facts(out)
        for what, sealed in EXPECTED.get(log, {}).items():
            say(what in got and seal(got[what]) == sealed, f"{log}: {what}" + ("" if what in got else " (no line starts with these words)"))
        if log == "big.log":
            say(time.time() - start < 20, "big.log: 120,000 lines in less than 20 seconds")

    for arguments, what in (((), "no file name"), (("missing.log",), "a file that does not exist"), (("empty.log",), "an empty file"),
                            (("nologins.log",), "a file without login lines")):
        code, out, err = run(*arguments)
        say(code != 0 and "Traceback" not in err and (out + err).strip(), f"{what}: a clear message, no traceback, and a failure code")
    say("missing.log" in "".join(run("missing.log")[1:]), "the message repeats the name of the missing file")

    report = HERE / "self_check_report.csv"
    report.unlink(missing_ok=True)
    code, _, _ = run("main.log", report.name)
    text = report.read_text(encoding="utf-8").splitlines() if report.exists() else []
    say(code == 0 and text[:1] == ["address,failed,got_in,verdict"] and seal([ln.split(",")[:2] for ln in text[1:]]) == EXPECTED.get("csv"), "the CSV file has the right header and rows")
    if text:
        report.write_text("evidence", encoding="utf-8")
        code, _, err = run("main.log", report.name)
        say(code != 0 and "Traceback" not in err and report.read_text(encoding="utf-8") == "evidence", "an existing report is never overwritten")
    report.unlink(missing_ok=True)

    tree = ast.parse((HERE / "logreader.py").read_text(encoding="utf-8"))
    functions = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
    say(len(functions) >= 5, f"at least 5 functions (you have {len(functions)})")
    bare = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.ExceptHandler) and (n.type is None or getattr(n.type, "id", "") in ("Exception", "BaseException"))]
    say(not bare, "every except names the error it expects" + (f" (look at line {bare[0]})" if bare else ""))

    if (HERE / "test_logreader.py").exists():
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_logreader.py"], cwd=HERE, capture_output=True, text=True)
        last = (r.stdout.strip().splitlines() or [r.stderr.strip()[-80:]])[-1]
        n = next((int(a) for a, b in zip(last.split(), last.split()[1:]) if b.startswith("passed")), 0)
        say(r.returncode == 0 and n >= 6, f"your own tests pass, and there are at least 6 (pytest says: {last})")

    history = subprocess.run(["git", "log", "--oneline", "--", "."], cwd=HERE, capture_output=True, text=True).stdout.splitlines()
    say(len(history) >= 8, f"at least 8 commits in this folder (you have {len(history)})")
    print(f"\n{passed} of {total} checks passed\n\nYour commits:")
    print("\n".join(history[:30]) or "(none)")


main()
sys.exit(passed != total)
