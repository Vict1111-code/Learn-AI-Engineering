#!/usr/bin/env python3
"""Self-check for the cy09 project. Not a grader; it catches the obvious misses.

Run from inside your cy09-skeleton folder:  python3 self_check.py .
"""
import sys
from pathlib import Path

REQUIRED = ["retrieve.py", "prompt.py", "tools.py", "policy.py", "audit.py", "app.py", "BOUNDARIES.md"]


def check(folder: Path):
    problems = []
    for name in REQUIRED:
        if not (folder / name).exists():
            problems.append(f"missing file: {name}")

    doc = folder / "BOUNDARIES.md"
    if doc.exists():
        text = doc.read_text().lower()
        if not any(w in text for w in ("untrusted", "trust boundary", "boundaries")):
            problems.append("BOUNDARIES.md never mentions the untrusted inputs / trust boundaries")
        if not any(w in text for w in ("human", "approve", "approval")):
            problems.append("BOUNDARIES.md never mentions the human on risky actions")

    # a crude check that the prompt is not built by concatenation
    prompt = folder / "prompt.py"
    if prompt.exists():
        src = prompt.read_text()
        if "system +" in src or '+ user_message' in src.replace(" ", " "):
            problems.append("prompt.py looks like it concatenates into the system slot; keep the parts separate")
    return problems


def main(argv):
    folder = Path(argv[1]) if len(argv) > 1 else Path(".")
    problems = check(folder)
    if problems:
        print(f"{len(problems)} thing(s) to look at:")
        for p in problems:
            print(" -", p)
        return 1
    print("No obvious misses. Now read BOUNDARIES.md as an outsider would.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
