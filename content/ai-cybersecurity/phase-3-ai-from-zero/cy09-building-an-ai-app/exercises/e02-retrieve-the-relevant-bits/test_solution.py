from solution import retrieve

CHUNKS = ["refunds take five days", "shipping is free", "returns need a receipt"]


def test_picks_most_relevant():
    assert retrieve("how long do refunds take", CHUNKS, k=1) == ["refunds take five days"]


def test_top_k_order():
    out = retrieve("refunds and returns", CHUNKS, k=2)
    assert out == ["refunds take five days", "returns need a receipt"]


def test_tie_breaks_by_original_order():
    chunks = ["alpha beta", "beta alpha", "gamma"]
    # first two tie on the word "beta"; the earlier one must come first
    assert retrieve("beta", chunks, k=2) == ["alpha beta", "beta alpha"]


def test_k_caps_results():
    assert len(retrieve("x", CHUNKS, k=2)) == 2
    assert len(retrieve("x", CHUNKS, k=99)) == 3


def test_case_insensitive():
    assert retrieve("REFUNDS", CHUNKS, k=1) == ["refunds take five days"]
