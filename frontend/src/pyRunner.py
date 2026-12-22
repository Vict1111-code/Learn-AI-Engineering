import asyncio, contextlib, io, os, re, shutil, sys, time


class _SleepSelector:
    """Stands in for an I/O selector: the exercises only wait on timers, never on sockets."""

    def select(self, timeout=None):
        if timeout is None:
            raise RuntimeError("Deadlock: every coroutine is waiting and nothing can wake them up.")
        if timeout > 0:
            time.sleep(timeout)
        return []


class _SyncLoop(asyncio.BaseEventLoop):
    """Event loop that blocks until done. Pyodide's own loop needs JS stack switching, which is not
    available from a synchronous call or in every browser, so asyncio.run() would fail."""

    def __init__(self):
        super().__init__()
        self._selector = _SleepSelector()

    def _process_events(self, event_list):
        pass

    def _write_to_self(self):
        pass


def _run(main, *, debug=None, loop_factory=None):
    if not asyncio.iscoroutine(main):
        raise ValueError(f"a coroutine was expected, got {main!r}")
    outer = asyncio._get_running_loop()
    if isinstance(outer, _SyncLoop):
        main.close()
        raise RuntimeError("asyncio.run() cannot be called from a running event loop")
    asyncio._set_running_loop(None)
    loop = _SyncLoop()
    try:
        return loop.run_until_complete(main)
    finally:
        try:
            pending = asyncio.all_tasks(loop)
            for t in pending:
                t.cancel()
            if pending:
                loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
            loop.run_until_complete(loop.shutdown_asyncgens())
        finally:
            loop.close()
            asyncio._set_running_loop(outer)


asyncio.run = _run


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
