#!/usr/bin/env python3
"""Self-check for the cy08 project. Not a grader; it catches the obvious misses.

Run from inside your cy08-model folder:  python3 self_check.py .
"""
import json
import sys
from pathlib import Path

REQUIRED = ["split.py", "model.py", "report.md", "metrics.json", "checks.py"]


def check(folder: Path):
    problems = []
    for name in REQUIRED:
        if not (folder / name).exists():
            problems.append(f"missing file: {name}")

    metrics_path = folder / "metrics.json"
    if metrics_path.exists():
        try:
            m = json.loads(metrics_path.read_text())
        except ValueError as problem:
            problems.append(f"metrics.json is not valid JSON: {problem}")
            m = {}
        for key in ("precision", "recall"):
            if key not in m:
                problems.append(f"metrics.json has no {key} (accuracy alone is not enough)")

    report = folder / "report.md"
    if report.exists():
        text = report.read_text().lower()
        if "baseline" not in text:
            problems.append("report.md never mentions the baseline")
        if "recall" not in text:
            problems.append("report.md never mentions recall")
        if not any(w in text for w in ("second layer", "human", "alone")):
            problems.append("report.md does not say whether to rely on the model alone")
    return problems


def main(argv):
    folder = Path(argv[1]) if len(argv) > 1 else Path(".")
    problems = check(folder)
    if problems:
        print(f"{len(problems)} thing(s) to look at:")
        for p in problems:
            print(" -", p)
        return 1
    print("No obvious misses. Now read the report as an outsider would.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
