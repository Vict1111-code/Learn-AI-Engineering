#!/usr/bin/env python3
"""Self-check for the cy07 assessment. Not a grader: it catches the obvious misses.

Run it from inside your `cy07-assessment` folder:

    python3 self_check.py .

Green here is the floor, not the ceiling. The marks come from the rubric, read by a human.
It never reads the target; it only reads the files you are about to hand in.
"""
import json
import re
import sys
from pathlib import Path

REQUIRED = ["SCOPE.md", "RECON.md", "findings.json", "report.md", "detections.md", "REPAIR.md"]
# a captured secret must never travel in a committed file
SECRET = re.compile(r"\b(password|token|secret|api_key)\b\s*[:=]\s*\S+"
                    r"|authorization\s*:\s*bearer\s+\S+", re.IGNORECASE)


def load_findings(folder):
    try:
        return json.loads((folder / "findings.json").read_text())
    except (OSError, ValueError) as problem:
        return problem


def check(folder):
    problems = []

    for name in REQUIRED:
        if not (folder / name).exists():
            problems.append(f"missing file: {name}")

    for path in folder.glob("*.md"):
        text = path.read_text(errors="replace")
        if SECRET.search(text):
            problems.append(f"{path.name}: looks like it still holds a secret; redact before you hand in")

    findings = load_findings(folder)
    if isinstance(findings, Exception):
        problems.append(f"findings.json could not be read as JSON: {findings}")
        return problems
    if not isinstance(findings, list) or not findings:
        problems.append("findings.json should be a non-empty list of findings")
        return problems

    for i, f in enumerate(findings, 1):
        where = f.get("id", f"#{i}")
        for key in ("id", "title", "attack_id", "severity", "where", "impact", "detection", "repair"):
            if not f.get(key):
                problems.append(f"finding {where}: no {key}")
        if f.get("proven") not in (True, False):
            problems.append(f"finding {where}: 'proven' must be true or false")
        if f.get("severity") not in ("low", "medium", "high"):
            problems.append(f"finding {where}: severity should be low, medium or high")

    if all(f.get("severity") == "high" for f in findings) and len(findings) > 2:
        problems.append("every finding is 'high'; real risk is rarely all one level, read them again")

    return problems


def main(argv):
    folder = Path(argv[1]) if len(argv) > 1 else Path(".")
    problems = check(folder)
    if problems:
        print(f"{len(problems)} thing(s) to look at:")
        for p in problems:
            print(" -", p)
        return 1
    print("No obvious misses. Now read it as a manager would.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
