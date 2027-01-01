import numpy as np
import pytest
from solution import backprop_norms, cell_memory, forget_gate, steps_until_faded


def states(Wh, T, seed=0):
    rng = np.random.default_rng(seed)
    h, out = np.zeros(Wh.shape[0]), []
    for _ in range(T):
        h = np.tanh(rng.normal(size=Wh.shape[0]) + h @ Wh)
        out.append(h)
    return np.array(out)


def test_first_norm_is_the_gradient_itself():
    Wh = np.eye(3) * 0.5
    H = states(Wh, 4)
    norms = backprop_norms(Wh, H, np.array([3.0, 4.0, 0.0]))
    assert len(norms) == 4 and norms[0] == pytest.approx(5.0)


def test_one_step_by_hand():
    Wh = np.array([[0.5, 0.0], [0.2, 1.0]])
    H = np.array([[0.1, 0.2], [0.6, -0.8]])
    g = np.array([1.0, 1.0])
    second = (g * (1 - H[1] ** 2)) @ Wh.T
    assert backprop_norms(Wh, H, g) == pytest.approx([np.sqrt(2), np.linalg.norm(second)])


def test_zero_hidden_states_keep_only_the_matrix():
    Wh = np.eye(2) * 0.5
    norms = backprop_norms(Wh, np.zeros((5, 2)), np.array([1.0, 0.0]))
    assert norms == pytest.approx([1.0, 0.5, 0.25, 0.125, 0.0625])


def test_small_weights_fade_and_the_count_is_found():
    Wh = np.random.default_rng(1).normal(size=(8, 8)) * 0.1
    norms = backprop_norms(Wh, states(Wh, 30), np.ones(8))
    k = steps_until_faded(norms, 0.01)
    assert k is not None and 1 <= k <= 10
    assert all(n < 0.01 * norms[0] for n in norms[k:k + 1])


def test_steps_until_faded_edges():
    assert steps_until_faded([1.0, 0.5, 0.2], 0.1) is None
    assert steps_until_faded([1.0, 0.5, 0.2, 0.05], 0.1) == 3
    assert steps_until_faded([2.0, 0.02], 0.01) is None       # 0.02 is not below 0.02


def test_cell_memory_and_forget_bias():
    assert cell_memory(0.5, 3) == pytest.approx(0.125)
    assert cell_memory(1.0, 100) == 1.0
    assert cell_memory(0.9, 0) == 1.0
    assert forget_gate(0.0) == pytest.approx(0.5)
    assert forget_gate(1.0) == pytest.approx(0.7311, abs=1e-4)
    assert cell_memory(forget_gate(1.0), 40) < 1e-5
    assert cell_memory(forget_gate(3.0), 40) == pytest.approx(0.143, abs=0.001)
