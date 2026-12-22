#!/usr/bin/env python3
"""For every exercise: reference.py must pass its tests and starter.py must fail them.

Usage: python scripts/verify_exercises.py [content_dir]
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "content"


def run(ex: Path, impl: str) -> int:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        shutil.copy(ex / impl, t / "solution.py")
        shutil.copy(ex / "test_solution.py", t / "test_solution.py")
        r = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", str(t)],
            capture_output=True, text=True, cwd=t,
        )
        return r.returncode


def main() -> int:
    bad = 0
    exercises = sorted(p.parent for p in ROOT.rglob("test_solution.py"))
    for ex in exercises:
        ref_ok = run(ex, "reference.py") == 0
        starter_fails = run(ex, "starter.py") != 0
        status = "ok " if ref_ok and starter_fails else "BAD"
        if status == "BAD":
            bad += 1
        print(f"{status} {ex.relative_to(ROOT)}  reference_passes={ref_ok} starter_fails={starter_fails}")
    print(f"\n{len(exercises)} exercises, {bad} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
