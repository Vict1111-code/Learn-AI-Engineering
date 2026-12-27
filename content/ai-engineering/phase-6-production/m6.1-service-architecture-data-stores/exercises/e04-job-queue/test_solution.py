from solution import JobQueue


def test_order_and_duplicates():
    q = JobQueue()
    assert q.submit("embed-kora", {}, now=0)
    assert q.submit("embed-lumen", {}, now=0)
    assert not q.submit("embed-kora", {}, now=1)
    assert q.next_ready(0) == "embed-kora"
    assert q.state("embed-kora") == "running"
    assert q.next_ready(0) == "embed-lumen"
    assert q.next_ready(0) is None


def test_backoff_then_success():
    q = JobQueue(max_attempts=3, base_delay=2)
    q.submit("j", {}, now=10)
    assert q.next_ready(10) == "j"
    q.fail("j", now=11)
    assert q.state("j") == "queued" and q.attempts("j") == 1
    assert q.next_ready(12) is None          # ready again at 13
    assert q.next_ready(13) == "j"
    q.fail("j", now=13)                       # ready again at 13 + 4
    assert q.next_ready(16) is None and q.next_ready(17) == "j"
    q.succeed("j")
    assert q.state("j") == "done" and q.dead_letters() == []


def test_dead_letters():
    q = JobQueue(max_attempts=2, base_delay=1)
    q.submit("a", {}, 0)
    q.submit("b", {}, 0)
    q.next_ready(0)
    q.fail("a", 0, retryable=False)          # a bad payload: no point retrying
    assert q.state("a") == "dead"
    q.next_ready(0)
    q.fail("b", 0)
    q.next_ready(1)
    q.fail("b", 1)                            # second failure reaches max_attempts
    assert q.state("b") == "dead"
    assert q.dead_letters() == ["a", "b"]


def test_waiting_longest_goes_first():
    q = JobQueue(base_delay=5)
    q.submit("x", {}, 0)
    q.next_ready(0)
    q.fail("x", 0)                            # ready at 5
    q.submit("y", {}, 3)
    assert q.next_ready(6) == "y"             # y has been ready since 3, x only since 5
    assert q.next_ready(6) == "x"
