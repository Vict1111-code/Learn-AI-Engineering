from solution import can_replace, next_nonce, stuck

GWEI = 10**9


def test_a_fresh_account():
    assert next_nonce(0, set()) == 0 and stuck(0, set()) == []


def test_after_the_waiting_ones():
    assert next_nonce(41, {41, 42}) == 43


def test_fridays_problem():
    assert stuck(41, {42, 43, 44}) == [42, 43, 44]
    assert next_nonce(41, {42, 43, 44}) == 41, "the gap is the next nonce: fill it"


def test_nothing_is_stuck_without_a_gap():
    assert stuck(41, {41, 42, 43}) == []


def test_a_gap_in_the_middle():
    assert stuck(10, {10, 11, 13, 14}) == [13, 14]
    assert next_nonce(10, {10, 11, 13, 14}) == 12


def test_old_nonces_are_ignored():
    assert stuck(41, {39, 40, 42}) == [42]
    assert next_nonce(41, {39, 40}) == 41


def test_a_good_replacement():
    old = {"nonce": 41, "max_fee": 30 * GWEI, "max_priority": 1 * GWEI}
    assert can_replace(old, {"nonce": 41, "max_fee": 33 * GWEI, "max_priority": 1_100_000_000})


def test_too_little_more():
    old = {"nonce": 41, "max_fee": 30 * GWEI, "max_priority": 1 * GWEI}
    assert not can_replace(old, {"nonce": 41, "max_fee": 32 * GWEI, "max_priority": 2 * GWEI})
    assert not can_replace(old, {"nonce": 41, "max_fee": 60 * GWEI, "max_priority": 1_099_999_999})


def test_another_nonce_is_not_a_replacement():
    old = {"nonce": 41, "max_fee": 30 * GWEI, "max_priority": 1 * GWEI}
    assert not can_replace(old, {"nonce": 42, "max_fee": 90 * GWEI, "max_priority": 5 * GWEI})


def test_exactly_ten_percent():
    old = {"nonce": 7, "max_fee": 1000, "max_priority": 10}
    assert can_replace(old, {"nonce": 7, "max_fee": 1100, "max_priority": 11})
    assert not can_replace(old, {"nonce": 7, "max_fee": 1099, "max_priority": 11})
