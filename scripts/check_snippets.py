#!/usr/bin/env python3
"""Run every ```python block in lessons and compare quoted output.

1. Every block must run without raising (a deliberate fragment starts with `# not runnable`).
2. If a block is followed by prose that says it "prints" and then a ```text block, the block's
   stdout must equal that text, line by line. Lessons quote numbers, so a mismatch means a lesson is lying.
3. If the prose says "It stops with", the block must fail and its traceback must equal the text. The ~~~^^^ marks are
   not compared, because they differ between Python versions.

Each block runs in its own empty folder, so lessons may write files. A block whose first line says "real terminal" is run here but
is not offered in the page's scratchpad, and one that starts with "# Needs the internet" is not run at all.

Usage: python scripts/check_snippets.py [content_dir]
"""
import contextlib
import io
import linecache
import os
import re
import sys
import tempfile
import traceback
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "content"
PAIR = re.compile(r"```python\n((?:(?!```).)*)```(?P<gap>(?:(?!```).){0,600}?)```text\n(?P<out>.*?)```", re.S)
bad = n = compared = 0


def norm(s: str) -> list[str]:
    return [ln.rstrip() for ln in s.strip().splitlines() if not re.fullmatch(r"\s*[~^]+\s*", ln)]


def failure(code: str) -> str:
    """What a learner sees when practice.py stops."""
    Path("practice.py").write_text(code)
    linecache.clearcache()
    try:
        exec(compile(code, "practice.py", "exec"), {"__name__": "__main__"})
    except Exception as e:  # noqa: BLE001
        tb = e.__traceback__
        while tb and tb.tb_frame.f_code.co_filename != "practice.py":
            tb = tb.tb_next
        return "".join(traceback.format_exception(type(e), e, tb))
    return "(it did not stop)"


for md in sorted(ROOT.rglob("concepts/*.md")) + sorted(ROOT.rglob("examples.md")):
    text = md.read_text()
    expected = {m.start(): (m.group("gap"), m.group("out")) for m in PAIR.finditer(text)}
    for i, m in enumerate(re.finditer(r"```python\n(.*?)```", text, re.S)):
        code = m.group(1)
        if "# not runnable" in code or code.startswith("# Needs the internet"):
            continue
        n += 1
        os.chdir(tempfile.mkdtemp())
        if m.start() in expected and "It stops with" in expected[m.start()][0]:
            compared += 1
            got, want = norm(failure(code)), norm(expected[m.start()][1])
            if got != want:
                bad += 1
                print(f"MISMATCH {md.relative_to(ROOT)} block {i}\n  quoted: {want}\n  actual: {got}")
            continue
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
