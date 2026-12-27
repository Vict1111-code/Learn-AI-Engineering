import pytest
from solution import attacker_success, blocks_needed, desk_policy

PAPER_Q01 = [1.0000000, 0.2045873, 0.0509779, 0.0131722, 0.0034552, 0.0009137, 0.0002428, 0.0000647, 0.0000173, 0.0000046, 0.0000012]
PAPER_Q03 = {0: 1.0, 5: 0.1773523, 10: 0.0416605, 15: 0.0101008, 20: 0.0024804, 25: 0.0006132, 30: 0.0001522, 35: 0.0000379, 40: 0.0000095, 45: 0.0000024, 50: 0.0000006}


@pytest.mark.parametrize("z", range(11))
def test_the_papers_table_for_a_tenth(z):
    assert round(attacker_success(0.1, z), 7) == PAPER_Q01[z]


@pytest.mark.parametrize("z", list(PAPER_Q03))
def test_the_papers_table_for_three_tenths(z):
    assert round(attacker_success(0.3, z), 7) == PAPER_Q03[z]


@pytest.mark.parametrize("q", [0.5, 0.6, 1.0])
def test_half_or_more_always_wins(q):
    assert attacker_success(q, 1000) == 1.0


def test_more_blocks_are_always_safer():
    values = [attacker_success(0.25, z) for z in range(30)]
    assert all(a > b for a, b in zip(values, values[1:]))


@pytest.mark.parametrize("q, z", [(0.10, 5), (0.15, 8), (0.20, 11), (0.25, 15), (0.30, 24), (0.35, 41), (0.40, 89), (0.45, 340)])
def test_the_papers_second_table(q, z):
    assert blocks_needed(q, 0.001) == z


def test_no_number_is_enough_at_half():
    with pytest.raises(ValueError):
        blocks_needed(0.5, 0.001)


def test_small_deposits_wait_less():
    assert desk_policy(0.01, 0.1, 0.01) == 1
    assert desk_policy(2, 0.1, 0.01) == 4
    assert desk_policy(200, 0.1, 0.01) == 8
    assert desk_policy(200, 0.3, 0.01) == 35


def test_at_least_one_block():
    assert desk_policy(0.000001, 0.01, 1) == 1
