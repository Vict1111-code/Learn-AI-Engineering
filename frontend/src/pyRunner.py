import io, os, sys, re, shutil, contextlib

def run_exercise(solution_src: str, test_src: str, run_id: int) -> dict:
    import pytest
    d = f"/tmp/run_{run_id}"
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    with open(f"{d}/solution.py", "w") as f:
        f.write(solution_src)
    with open(f"{d}/test_solution.py", "w") as f:
        f.write(test_src)
    for m in ("solution", "test_solution"):
        sys.modules.pop(m, None)
    sys.path.insert(0, d)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            code = pytest.main(["-q", "--tb=short", "-p", "no:cacheprovider", "--rootdir", d, f"{d}/test_solution.py"])
    finally:
        sys.path.remove(d)
        for m in ("solution", "test_solution"):
            sys.modules.pop(m, None)
    out = buf.getvalue()
    summary = next((l for l in reversed(out.strip().splitlines()) if re.search(r"\d+ (passed|failed|error)", l)), "")
    passed = sum(int(x) for x in re.findall(r"(\d+) passed", summary))
    failed = sum(int(x) for x in re.findall(r"(\d+) (?:failed|error)", summary))
    return {"ok": int(code) == 0, "passed": passed, "total": passed + failed, "output": out}
