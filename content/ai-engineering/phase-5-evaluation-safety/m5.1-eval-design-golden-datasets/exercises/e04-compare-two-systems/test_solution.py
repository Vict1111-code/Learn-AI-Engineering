import math
import random

import pytest
from solution import bootstrap_diff, decide, mcnemar_exact, paired_counts, wilson


def pair(n_both, n_neither, fixed, broke):
    a = [1] * n_both + [0] * n_neither + [0] * fixed + [1] * broke
    b = [1] * n_both + [0] * n_neither + [1] * fixed + [0] * broke
    return a, b


def test_wilson():
    assert wilson(90, 100) == (0.8256, 0.9448)
    assert wilson(0, 10)[0] == 0.0 and wilson(10, 10)[1] == 1.0
    with pytest.raises(ValueError):
        wilson(0, 0)


def test_paired_counts():
    a, b = pair(152, 22, 18, 8)
    assert paired_counts(a, b) == {"both": 152, "neither": 22, "fixed": 18, "broke": 8}
    with pytest.raises(ValueError):
        paired_counts([1], [1, 0])


def test_mcnemar():
    assert mcnemar_exact(18, 8) == round(2 * sum(math.comb(26, i) for i in range(9)) / 2 ** 26, 4)
    assert mcnemar_exact(9, 4) == 0.2668
    assert mcnemar_exact(0, 0) == 1.0 and mcnemar_exact(5, 5) == 1.0
    assert mcnemar_exact(30, 5) < 0.001


def reference_bootstrap(a, b, rounds, seed):
    rng = random.Random(seed)
    d = sorted(sum(b[i] - a[i] for i in [rng.randrange(len(a)) for _ in range(len(a))]) / len(a) for _ in range(rounds))
    return round(d[int(0.025 * rounds)], 4), round(d[int(0.975 * rounds) - 1], 4), round(sum(x > 0 for x in d) / rounds, 4)


def test_bootstrap_matches_the_rule():
    a, b = pair(152, 22, 18, 8)
    assert bootstrap_diff(a, b, rounds=500, seed=3) == reference_bootstrap(a, b, 500, 3)
    low, high, share = bootstrap_diff(a, b)
    assert low <= 0.05 <= high and 0.9 < share < 1.0


def test_decide():
    assert decide(*pair(152, 22, 18, 8)) == "need more data"
    assert decide(*pair(140, 20, 35, 5)) == "switch"
    assert decide(*pair(160, 20, 10, 10)) == "keep"
    assert decide(*pair(150, 20, 8, 22)) == "keep"
    assert decide(*pair(170, 18, 7, 5)) == "need more data"
