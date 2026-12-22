#!/usr/bin/env python3
"""Run every ```python block in concept files; fail if any raises.

Lessons quote numbers printed by their snippets, so a broken snippet means a lesson is lying.
Usage: python scripts/check_snippets.py [content_dir]
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "content"
bad = 0
n = 0
for md in sorted(ROOT.rglob("concepts/*.md")) + sorted(ROOT.rglob("examples.md")):
    for i, m in enumerate(re.finditer(r"```python\n(.*?)```", md.read_text(), re.S)):
        code = m.group(1)
        if "# not runnable" in code:
            continue
        n += 1
        try:
            exec(compile(code, f"{md.name}#{i}", "exec"), {"__name__": "__snippet__"})
        except SystemExit as e:  # snippet exits by design (e.g. missing env var demo)
            print(f"skip {md.relative_to(ROOT)} block {i}: exited ({e})")
        except Exception as e:  # noqa: BLE001
            bad += 1
            print(f"FAIL {md.relative_to(ROOT)} block {i}: {type(e).__name__}: {e}")
print(f"{n} snippets run, {bad} failed")
sys.exit(1 if bad else 0)
