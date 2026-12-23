#!/usr/bin/env python3
"""AI Cybersecurity, module 6 project: the reference must pass self_check.py, and known mistakes must be found.

Usage: python scripts/verify_server_project.py      (needs git and pytest)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "content/ai-cybersecurity/phase-2-security/cy06-computer-weaknesses/project"
A = "audit.py"


def swap(old, new, file=A):
    def change(t):
        text = (t / file).read_text()
        assert old in text, (file, old[:70])
        (t / file).write_text(text.replace(old, new, 1))
    return change


def data(file, edit):
    def change(t):
        content = json.loads((t / file).read_text())
        edit(content)
        (t / file).write_text(json.dumps(content))
    return change


CASES = {   # name: (the mistake, words that must appear in the failed checks)
    "versions compared as text": (swap("return (order(epoch_a, epoch_b) or compare_part(maker_a, maker_b) or compare_part(revision_a, revision_b)) < 0", "return a < b"), "old-software"),
    "~ is an ordinary sign": (swap('-1 if sign == "~" else ', ""), "old-software"),
    "the latest date and not the earliest": (swap("due[name] = min(", "due[name] = max("), "old-software"),
    "0.1 is not enough": (swap('advisory["epss"] >= 0.1', 'advisory["epss"] > 0.1'), "old-software"),
    "0.0.0.0 is the only outside": (swap('if not (address.startswith("127.") or address == "::1")', 'if address == "0.0.0.0"'), "open-service"),
    "::1 is outside": (swap(' or address == "::1"', ""), "well has no findings"),
    "tcp and udp are the same": (swap('f"{port}/{kind}" not in agreed', 'port not in {a.split("/")[0] for a in agreed}'), "open-service"),
    "the last SSH value wins": (swap("settings.setdefault(keyword, value)", "settings[keyword] = value"), "well has no findings"),
    "Match is ignored": (swap('if keyword == "match":', 'if keyword == "never":'), "ssh-setting"),
    "Match all does not end a block": (swap('None if value.lower() == "all" else value', "value"), "well has no findings"),
    "a missing setting is fine": (swap('settings.get(k, defaults.get(k, "")) != wanted[k]', "settings.get(k, wanted[k]) != wanted[k]"), "ssh-setting"),
    "an empty shell cannot log in": (swap('not shell.endswith(("/nologin", "/false", "/sync"))', 'shell.endswith("sh")'), "second-root"),
    "nobody is a person": (swap("uid != NOBODY and ", ""), "well has no findings"),
    "the main group is forgotten": (swap(" + main_group.get(gid, [])", ""), "admin-group"),
    "only the script is checked": (swap("[PurePosixPath(path), *PurePosixPath(path).parents]", "[PurePosixPath(path)]"), "root-runs"),
    "missing files are fine": (swap("        if path not in known:\n            return True", "        if path not in known:\n            return False"), "root-runs"),
    "the group is forgotten": (swap(' or (rights & 0o020 != 0 and group != "root")', ""), "root-runs"),
    "setuid only for 4755": (swap("rights & 0o4000 and", "rights == 0o4755 and"), "setuid"),
    "a missing secret is fine": (swap('if p not in known or known[p][0] & 0o007', 'if p in known and known[p][0] & 0o007'), "open-secret"),
    "marks belong to the command": (swap('re.sub(r"^\\s*([A-Z_]+:\\s*)+", "", command)', 'command.replace("NOPASSWD:", "")'), "sudo-rule"),
    "an agreed rule for everybody": (swap("command not in agreed.get(who, [])", "command not in sum(agreed.values(), [])"), "sudo-rule"),
    "old copies count": (swap("good = [c for c in mine if timedelta(0) <= age(c[\"made\"]) <= timedelta(hours=hours)]", "good = mine"), "audit.py, backup"),
    "any test is a good test": (swap(' and c["restored"]["sha256"] == c["sha256"] for c in mine', " for c in mine"), "backup"),
    "SSH is always checked": (swap('if "openssh-server" in packages:', "if True:"), "without an SSH server"),
    "incomplete is clean": (swap("    if missing:", "    if False:"), "missing or empty part"),
    "sorted by rule": (swap('key=lambda f: (f["due"], f["rule"], f["thing"])', 'key=lambda f: (f["rule"], f["thing"])'), "right order"),
    "always exit code 0": (swap("return 1 if findings else 0", "return 0"), "exit codes"),
    "names reach the terminal": (swap('return "".join(c if c.isprintable() else "?" for c in text)', "return text"), "exit codes"),
    "a traceback for a missing file": (swap("(OSError, ValueError, KeyError, IndexError, TypeError)", "ZeroDivisionError"), "exit codes"),
    "the clock of my computer": (swap('now = datetime.fromisoformat(info(parts)["taken"])', "now = datetime.now()"), "well has no findings"),
    "tests that notice nothing": (lambda t: (t / "test_audit.py").write_text("\n".join(f"def test_{i}():\n    assert True\n" for i in range(12))), "at least 6 notice"),
    "a finding is forgotten in the plan": (data("plan.json", lambda p: p[6]["closes"].clear()), "every finding is closed"),
    "all in one evening": (data("plan.json", lambda p: (p[0]["closes"].extend(p[8]["closes"]), p.pop(8))), "every finding is closed"),
    "no way back": (data("plan.json", lambda p: p[4].update(back="undo it")), "a way back"),
    "too late": (data("plan.json", lambda p: [s.update(when="2027-01-29T08:00") for s in p[3:]]), "every finding is closed"),
    "the hidden administrator is accepted": (data("accepted.json", lambda a: a.append({**a[0], "rule": "second-root", "thing": "systemd-help"})), "accepted.json"),
    "accepted for ever": (data("accepted.json", lambda a: a[0].update(until="2029-01-01")), "accepted.json"),
    "still open after the repair": (swap("tcp LISTEN 0 511 *:443 *:*", "tcp LISTEN 0 511 *:443 *:*\ntcp LISTEN 0 9 *:21 *:*", "repaired.txt"), "only the accepted"),
    "secure, and nobody can work": (swap("tcp LISTEN 0 511 *:443 *:*\n", "", "repaired.txt"), "still works"),
    "the booking site cannot read its secret": (swap("640 root booking f", "600 root booking f", "repaired.txt"), "still works"),
    "the map of my computer is in Git": (lambda t: (t / "own.txt").write_text("x"), "own computer"),
    "the copy is not the same": (lambda t: (t / "restore.txt").write_text((t / "restore.txt").read_text().replace("after 45", "after 46")), "restore.txt"),
    "Mrs. Bello must know SSH": (swap("a hidden second administrator", "a second root account for SSH", "report.md"), "not one technical word"),
}


def run(change=None):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for folder in ("files", "reference"):
            for f in (P / folder).iterdir():
                if f.is_file():
                    shutil.copy(f, t)
        if change:
            change(t)
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run([*git, "init", "-q"], cwd=t, check=True)
        for i in range(12):
            (t / "diary.md").write_text(f"{i}")
            subprocess.run([*git, "add", "."], cwd=t, check=True)
            subprocess.run([*git, "commit", "-qm", f"Step {i}"], cwd=t, check=True)
        r = subprocess.run([sys.executable, "self_check.py"], cwd=t, capture_output=True, text=True, timeout=600, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        failed = [ln[6:] for ln in r.stdout.splitlines() if ln.startswith("FAIL")]
        assert (r.returncode == 0) == (not failed) and "checks passed" in r.stdout, r.stdout + r.stderr
        return failed, r.stdout


bad = 0
with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
    reference = pool.submit(run)
    jobs = {name: (pool.submit(run, change), words) for name, (change, words) in CASES.items()}
    failed, out = reference.result()
    print("ok  reference" if not failed else "BAD reference\n" + out)
    bad += bool(failed)
    for name, (job, words) in jobs.items():
        failed, _ = job.result()
        ok = any(words in f for f in failed)
        bad += not ok
        print(("ok  found: " if ok else "BAD not found: ") + name + ("" if ok else f"  {failed}"))
collect = subprocess.run(["bash", "-n", P / "files/collect.sh"], capture_output=True, text=True)
print("ok  collect.sh" if collect.returncode == 0 else "BAD collect.sh " + collect.stderr)
bad += collect.returncode != 0
print(f"\n{len(jobs) + 2} cases, {bad} problems")
sys.exit(bool(bad))
