from solution import back_to_mempool, best_tip, reorg

EASY, HEAVY = 0x1F0FFFFF, 0x1F03FFFF   # HEAVY: a quarter of the target, four times the work


def chain(*spec):
    blocks = {}
    for name, parent, bits, txs in spec:
        blocks[name] = {"parent": parent, "bits": bits, "txs": [f"reward-{name}", *txs]}
    return blocks


BASE = [("g", None, EASY, []), ("a1", "g", EASY, ["pay1"]), ("a2", "a1", EASY, ["pay2"])]


def test_one_chain():
    blocks = chain(*BASE)
    assert best_tip(blocks, ["g", "a1", "a2"]) == "a2"


def test_the_longer_of_two_fair_branches():
    blocks = chain(*BASE, ("b2", "a1", EASY, []), ("b3", "b2", EASY, []))
    assert best_tip(blocks, ["g", "a1", "a2", "b2", "b3"]) == "b3"


def test_a_tie_stays_with_the_first_one_heard():
    blocks = chain(*BASE, ("b2", "a1", EASY, []))
    assert best_tip(blocks, ["g", "a1", "a2", "b2"]) == "a2"
    assert best_tip(blocks, ["g", "a1", "b2", "a2"]) == "b2"


def test_two_heavy_blocks_beat_three_easy_ones():
    blocks = chain(*BASE, ("a3", "a2", EASY, []), ("a4", "a3", EASY, []), ("h2", "a1", HEAVY, []), ("h3", "h2", HEAVY, []))
    assert best_tip(blocks, ["g", "a1", "a2", "a3", "a4", "h2", "h3"]) == "h3"


def test_one_heavy_block_against_three_easy_ones():
    blocks = chain(*BASE, ("a3", "a2", EASY, []), ("a4", "a3", EASY, []), ("h2", "a1", HEAVY, []))
    assert best_tip(blocks, ["g", "a1", "a2", "a3", "a4", "h2"]) == "h2"   # 4 units of work against 3


def test_a_long_chain_does_not_need_recursion_limits():
    spec = [("g", None, EASY, [])] + [(f"x{i}", "g" if i == 0 else f"x{i - 1}", EASY, []) for i in range(400)]
    blocks = chain(*spec)
    assert best_tip(blocks, [s[0] for s in spec]) == "x399"


def test_reorg_paths():
    blocks = chain(*BASE, ("a3", "a2", EASY, []), ("b2", "a1", EASY, []), ("b3", "b2", EASY, []), ("b4", "b3", EASY, []))
    assert reorg(blocks, "a3", "b4") == (["a3", "a2"], ["b2", "b3", "b4"])
    assert reorg(blocks, "b4", "a3") == (["b4", "b3", "b2"], ["a2", "a3"])


def test_reorg_when_the_new_tip_only_extends():
    blocks = chain(*BASE, ("a3", "a2", EASY, []))
    assert reorg(blocks, "a2", "a3") == ([], ["a3"])


def test_payments_go_back_unless_they_are_mined_again():
    blocks = chain(*BASE, ("a3", "a2", EASY, ["pay3", "pay4"]), ("b2", "a1", HEAVY, ["pay2", "pay4-again"]))
    undo, redo = reorg(blocks, "a3", "b2")
    assert back_to_mempool(blocks, undo, redo) == ["pay3", "pay4"]


def test_rewards_never_go_back():
    blocks = chain(*BASE, ("b2", "a1", HEAVY, []))
    undo, redo = reorg(blocks, "a2", "b2")
    assert back_to_mempool(blocks, undo, redo) == ["pay2"]
