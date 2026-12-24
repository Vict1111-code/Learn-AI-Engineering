import pytest
from solution import compute_optimal, growth, tokens_per_parameter, train_flops, undertrained


def test_gpt3_compute_matches_its_paper():
    c = train_flops(175e9, 300e9)
    assert c == pytest.approx(3.15e23) and abs(c / 3.14e23 - 1) < 0.01


def test_tokens_per_parameter():
    assert tokens_per_parameter(175e9, 300e9) == pytest.approx(1.714, abs=0.001)
    assert tokens_per_parameter(70e9, 1.4e12) == pytest.approx(20)


def test_compute_optimal_uses_the_whole_budget():
    N, D = compute_optimal(1e21)
    assert train_flops(N, D) == pytest.approx(1e21) and D == pytest.approx(20 * N)
    N, D = compute_optimal(1e21, tokens_per_param=5)
    assert D == pytest.approx(5 * N) and train_flops(N, D) == pytest.approx(1e21)


def test_gophers_budget_predicts_chinchilla():
    N, D = compute_optimal(train_flops(280e9, 300e9))
    assert N == pytest.approx(64.8e9, rel=0.01) and D == pytest.approx(1.30e12, rel=0.01)
    assert abs(N / 70e9 - 1) < 0.1 and abs(D / 1.4e12 - 1) < 0.1


def test_close_to_chinchillas_own_table():
    N, D = compute_optimal(5.76e23)
    assert abs(N / 67e9 - 1) < 0.05 and abs(D / 1.5e12 - 1) < 0.1


def test_the_two_papers_disagree_on_growth():
    assert growth(10, 0.73) == pytest.approx(5.37, abs=0.01)
    assert growth(10, 0.5) == pytest.approx(3.162, abs=0.001)
    assert growth(1, 0.73) == 1


def test_undertrained():
    assert undertrained(175e9, 300e9) and undertrained(280e9, 300e9)
    assert not undertrained(70e9, 1.4e12) and not undertrained(1e9, 25e9)
