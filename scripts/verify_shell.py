#!/usr/bin/env python3
"""Keeps the browser practice terminal honest.

1. Every line in scripts/shell_cases.txt must give the same output and exit status in real bash and in the browser terminal.
2. Every ```bash block in a lesson that says what it prints must print exactly that, in both.
3. For every shell exercise (a folder with checks.yaml): reference.sh passes and starter.sh fails, in both.

Usage: python scripts/verify_shell.py      (needs bash and Node 22.18 or newer)
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = [
    {"path": "logs/auth.log", "content": "Jan 10 09:00:01 lab sshd[101]: Failed password for ada from 10.0.0.5 port 50001 ssh2\nJan 10 09:00:04 lab sshd[102]: Failed password for root from 10.0.0.5 port 50002 ssh2\nJan 10 09:01:10 lab sshd[103]: Accepted password for ada from 10.0.0.7 port 50003 ssh2\nJan 10 09:02:30 lab sshd[104]: Failed password for bob from 10.0.0.9 port 50004 ssh2\n"},
    {"path": "docs/a.txt", "content": "banana\napple\ncherry pie\napple\ndate\n"},
    {"path": "docs/b.txt", "content": "apple tart\nversion 1.2.3\npath /etc/hosts\n"},
    {"path": "docs/n.txt", "content": "10\n9\n100\n1\n"},
    {"path": "docs/c.csv", "content": "ada,30,pass\nbob,7,password\nzoe,100,pass\n"},
    {"path": "docs/colon.txt", "content": "a b:x y\nc d:x y\ne f:z w\n"},
    {"path": "docs/conf.ini", "content": "# comment\nport=22\n\nroot=no\n"},
    {"path": "docs/secret.txt", "content": "password=blue\n", "mode": "664"},
    {"path": "docs/big.dat", "content": "x" * 3000 + "\n", "mode": "640"},
    {"path": ".hidden", "content": "h\n"},
    {"path": "empty", "dir": True},
]
ENV = {"PATH": os.environ["PATH"], "LC_ALL": "C", "USER": "student"}


def build(files: list[dict], home: Path) -> None:
    for f in files:
        p = home / f["path"].removeprefix("/home/student/")
        if f.get("dir"):
            p.mkdir(parents=True, exist_ok=True)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(f.get("content", ""))
        for d in p.relative_to(home).parents:
            (home / d).chmod((home / d).stat().st_mode & 0o7777)
    for f in files:
        if "mode" in f:
            (home / f["path"].removeprefix("/home/student/")).chmod(int(str(f["mode"]), 8))


def bash(script: str, home: Path, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-c", script], cwd=cwd, env={**ENV, "HOME": str(home)}, capture_output=True, text=True, timeout=20)


def browser(jobs: list[dict]) -> list[dict]:
    r = subprocess.run(["node", "--no-warnings", str(ROOT / "frontend/tests/shell_run.mjs")], input=json.dumps(jobs), capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    return json.loads(r.stdout)


def tidy(s: str) -> str:
    return "\n".join(x.rstrip() for x in s.split("\n")).rstrip("\n")


LESSON = re.compile(r"```bash\n(?P<code>(?:(?!```).)*)```\n\nIt prints:\n\n```text\n(?P<out>.*?)```", re.S)


def lessons() -> int:
    """Lessons quote what their commands print. A learner will compare, so the quote has to be true."""
    content = ROOT / "content"
    found = [(p, m["code"], m["out"]) for p in sorted([*content.rglob("concepts/*.md"), *content.rglob("examples.md")]) for m in LESSON.finditer(p.read_text())]
    bad = 0
    for (p, code, out), mine in zip(found, browser([{"world": {"files": []}, "script": c} for _, c, _ in found])):
        with tempfile.TemporaryDirectory() as t:
            real = bash(code, Path(t), Path(t)).stdout
        for where, got in (("bash", real), ("browser", mine["stdout"])):
            if tidy(got) != tidy(out):
                bad += 1
                print(f"MISMATCH in {where}: {p.relative_to(content)}\n{code}  quoted: {out!r}\n  actual: {got!r}")
    print(f"{len(found)} lesson blocks compared with their quoted output, {bad} different")
    return bad


def names(v: str) -> list[str]:
    return [x.strip() for x in v.split("\n") if x.strip()]


def holds(k: dict, r: subprocess.CompletedProcess, cwd: Path) -> bool:
    if "stdout" in k: return tidy(r.stdout) == tidy(k["stdout"])
    if "stdout_has" in k: return all(x in r.stdout for x in names(k["stdout_has"]))
    if "stdout_lacks" in k: return not any(x in r.stdout for x in names(k["stdout_lacks"]))
    if "exists" in k: return all((cwd / p).exists() for p in names(k["exists"]))
    if "missing" in k: return not any((cwd / p).exists() for p in names(k["missing"]))
    if "mode" in k: return all((cwd / p).exists() and (cwd / p).stat().st_mode & 0o7777 == int(str(k["mode"]), 8) for p in names(k["path"]))
    if "file" in k:
        if not (cwd / k["file"]).is_file(): return False
        t = (cwd / k["file"]).read_text()
        if "equals" in k: return tidy(t) == tidy(k["equals"])
        if "has" in k: return all(x in t for x in names(k["has"]))
        return not any(x in t for x in names(k["lacks"]))
    if "status" in k: return r.returncode == k["status"]
    raise SystemExit(f"unknown check {k}")


def real_exercise(spec: dict, script: str) -> list[str]:
    failed = []
    for c in spec["cases"]:
        with tempfile.TemporaryDirectory() as t:
            home = Path(t)
            build([*(spec.get("files") or []), *(c.get("files") or [])], home)
            r = bash(script, home, home)
            failed += [f"{c['name']}: {k['name']}" for k in c["checks"] if not holds(k, r, home)]
    return failed


def main() -> int:
    os.umask(0o022)
    bad = 0
    text = (ROOT / "scripts/shell_cases.txt").read_text().replace("\\\n", "\\\0")
    cases = [c.replace("\\\0", "\\\n") for c in text.splitlines() if c.strip() and not c.startswith("{ERR}")]
    mine = browser([{"world": {"files": FIXTURE}, "script": c} for c in cases])
    for c, m in zip(cases, mine):
        with tempfile.TemporaryDirectory() as t:
            home = Path(t)
            build(FIXTURE, home)
            r = bash(c, home, home)
        if (tidy(r.stdout), r.returncode) != (tidy(m["stdout"]), m["status"]):
            bad += 1
            print(f"DIFFERENT  {c!r}\n  bash    [{r.returncode}] {r.stdout!r} {r.stderr!r}\n  browser [{m['status']}] {m['stdout']!r}")
    print(f"{len(cases)} commands compared with real bash, {bad} different")

    bad += lessons()
    exercises = sorted(p.parent for p in (ROOT / "content").rglob("checks.yaml"))
    for ex in exercises:
        spec = yaml.safe_load((ex / "checks.yaml").read_text())
        ref, start = (ex / "reference.sh").read_text(), (ex / "starter.sh").read_text()
        b_ref, b_start = browser([{"spec": spec, "script": ref}, {"spec": spec, "script": start}])
        r_ref = real_exercise(spec, ref)
        problems = [f"bash: {x}" for x in r_ref] + [f"browser: {x['name']}\n{x['hint']}" for x in b_ref["results"] if not x["ok"]]
        if b_start["ok"] or not real_exercise(spec, start):
            problems.append("the starter already passes")
        bad += bool(problems)
        print(("BAD " if problems else "ok  ") + str(ex.relative_to(ROOT / "content")), *problems, sep="\n     " if problems else " ")
    print(f"{len(exercises)} shell exercises, {bad} problems in total")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
