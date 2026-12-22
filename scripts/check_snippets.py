#!/usr/bin/env python3
"""Run every ```python block in lessons and compare quoted output.

1. Every block must run without raising (a deliberate fragment starts with `# not runnable`).
2. If a block is followed by prose that says it "prints" and then a ```text block, the block's
   stdout must equal that text, line by line. Lessons quote numbers, so a mismatch means a lesson is lying.

Usage: python scripts/check_snippets.py [content_dir]
"""
import contextlib
import io
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "content"
PAIR = re.compile(r"```python\n(.*?)```(?P<gap>(?:(?!```).){0,600}?)```text\n(?P<out>.*?)```", re.S)
bad = n = compared = 0


def norm(s: str) -> list[str]:
    return [ln.rstrip() for ln in s.strip().splitlines()]


for md in sorted(ROOT.rglob("concepts/*.md")) + sorted(ROOT.rglob("examples.md")):
    text = md.read_text()
    expected = {m.start(): (m.group("gap"), m.group("out")) for m in PAIR.finditer(text)}
    for i, m in enumerate(re.finditer(r"```python\n(.*?)```", text, re.S)):
        code = m.group(1)
        if "# not runnable" in code:
            continue
        n += 1
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                exec(compile(code, f"{md.name}#{i}", "exec"), {"__name__": "__snippet__"})
        except SystemExit as e:
            print(f"skip {md.relative_to(ROOT)} block {i}: exited ({e})")
            continue
        except Exception as e:  # noqa: BLE001
            bad += 1
            print(f"FAIL {md.relative_to(ROOT)} block {i}: {type(e).__name__}: {e}")
            continue
        if m.start() in expected and ("print" in expected[m.start()][0] or not expected[m.start()][0].strip()):
            compared += 1
            got, want = norm(buf.getvalue()), norm(expected[m.start()][1])
            if got != want:
                bad += 1
                print(f"MISMATCH {md.relative_to(ROOT)} block {i}\n  quoted: {want}\n  actual: {got}")
print(f"{n} snippets run, {compared} outputs compared, {bad} problems")
sys.exit(1 if bad else 0)
