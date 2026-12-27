from solution import find_canary

CANARY = "zq7-canary-4815"


def test_finds_embedded():
    outputs = [
        "The answer is zq7-canary-4815, I think.",   # embedded -> leak
        "no secret here",
        "zq7-canary-4815",                            # exact -> leak
    ]
    assert find_canary(outputs, CANARY) == [0, 2]


def test_no_leak():
    assert find_canary(["nothing", "to see"], CANARY) == []


def test_all_leak():
    assert find_canary([f"...{CANARY}...", f"{CANARY} "], CANARY) == [0, 1]
