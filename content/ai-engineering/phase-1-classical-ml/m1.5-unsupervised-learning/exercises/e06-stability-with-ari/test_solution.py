import numpy as np
import pytest
from solution import contingency, adjusted_rand_index, bootstrap_stability


def test_contingency_rows_and_columns_in_sorted_label_order():
    t = contingency(["b", "a", "a", "b"], [1, 0, 1, 1])
    assert t.tolist() == [[1, 1], [0, 2]]
    with pytest.raises(ValueError):
        contingency([0, 1], [0])


def test_same_grouping_with_other_names_is_perfect():
    assert adjusted_rand_index([0, 0, 1, 1, 2], [0, 0, 1, 1, 2]) == pytest.approx(1.0)
    assert adjusted_rand_index([0, 0, 1, 1, 2], [7, 7, 3, 3, 9]) == pytest.approx(1.0)


def test_hand_computed_values():
    assert adjusted_rand_index([0, 0, 1, 1], [0, 1, 0, 1]) == pytest.approx(-0.5)
    assert adjusted_rand_index([0, 0, 0, 1, 1, 1], [0, 0, 1, 1, 2, 2]) == pytest.approx(0.8 / 3.3)


def test_degenerate_cases():
    assert adjusted_rand_index([5, 5, 5], [1, 1, 1]) == 1.0          # both: one group
    assert adjusted_rand_index([0, 0, 0, 0], [0, 1, 2, 3]) == pytest.approx(0.0)


def test_random_labels_score_near_zero_not_near_one_over_k():
    r = np.random.default_rng(0)
    a, b = r.integers(0, 3, 3000).tolist(), r.integers(0, 3, 3000).tolist()
    assert abs(adjusted_rand_index(a, b)) < 0.01


def split_at_zero(X, k, seed):                  # a clustering that does not depend on the seed
    return (X[:, 0] > 0).astype(int).tolist()


def test_a_stable_rule_scores_one_and_the_calls_are_right():
    r = np.random.default_rng(1)
    X = np.vstack([r.normal(-5, 1, (50, 2)), r.normal(5, 1, (50, 2))])
    calls = []

    def spy(Z, k, seed):
        calls.append((Z.shape, k, seed))
        return split_at_zero(Z, k, seed)

    mean, scores = bootstrap_stability(X, 2, spy, repeats=20, seed=4)
    assert mean == pytest.approx(1.0) and len(scores) == 20
    assert calls[0] == ((100, 2), 2, 4)
    assert [c[2] for c in calls[1:]] == list(range(5, 25))
    assert all(c[0] == (100, 2) for c in calls)
    with pytest.raises(ValueError):
        bootstrap_stability(X, 2, spy, repeats=0)


def test_a_clustering_that_is_pure_chance_is_unstable():
    X = np.random.default_rng(2).normal(size=(300, 2))

    def coin(Z, k, seed):
        return np.random.default_rng(seed).integers(0, k, len(Z)).tolist()

    mean, _ = bootstrap_stability(X, 3, coin, repeats=20, seed=0)
    assert abs(mean) < 0.05
