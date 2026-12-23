import numpy as np
import pytest
from solution import BatchNorm, init_std, layer_norm

X = np.array([[1.0, 2, 3], [4, 0, -1], [2, 2, 8], [-3, 5, 1]])
# PyTorch 2.16, float64. BATCH: one training batch X. RUNNING and PREDICT: after a second training batch, X * 2 + 1.
LAYER = [[-1.22473569, 1.0, -0.387632157], [1.38872866, 0.0741808922, -1.46290955], [-0.707106339, -0.414212678, -0.292893661], [-1.2247443, 3.44948859, -1.0]]
BATCH = [[0.0, -0.140027789, 0.0747434759], [1.17669591, -1.2602501, -1.12115214], [0.392231969, -0.140027789, 1.56961299], [-1.56892787, 1.54030568, -0.523204331]]
RUNNING_MEAN, RUNNING_VAR = [0.39, 0.7525, 0.8975], [5.05666667, 2.8925, 8.11916667]
PREDICT = [[0.271267174, 0.73350507, 0.737870264], [1.60536803, -0.442454962, -0.66592572], [0.715967458, 0.73350507, 2.49261524], [-1.50753397, 2.49744512, 0.0359722721]]


def test_layer_norm_same_as_pytorch():
    assert layer_norm(X, np.array([1.0, 2.0, 0.5]), np.array([0.0, 1.0, -1.0])) == pytest.approx(np.array(LAYER), abs=1e-7)


def test_batch_norm_same_as_pytorch():
    bn = BatchNorm(3)
    assert bn.forward(X, training=True) == pytest.approx(np.array(BATCH), abs=1e-7)
    bn.forward(X * 2 + 1, training=True)
    assert bn.running_mean == pytest.approx(RUNNING_MEAN) and bn.running_var == pytest.approx(RUNNING_VAR)
    assert bn.forward(X, training=False) == pytest.approx(np.array(PREDICT), abs=1e-7)


def test_layer_norm_treats_each_row_alone():
    g, b = np.ones(3), np.zeros(3)
    assert layer_norm(X[:1], g, b) == pytest.approx(layer_norm(X, g, b)[:1])


def test_batch_norm_output_depends_on_the_neighbours():
    a, b = BatchNorm(3).forward(X, True)[0], BatchNorm(3).forward(X[:2], True)[0]
    assert not np.allclose(a, b)


def test_prediction_changes_nothing_and_works_for_one_row():
    bn = BatchNorm(3)
    bn.forward(X, True)
    mean, var = bn.running_mean.copy(), bn.running_var.copy()
    one = bn.forward(X[:1], training=False)
    assert one == pytest.approx(bn.forward(X, training=False)[:1])
    assert np.array_equal(mean, bn.running_mean) and np.array_equal(var, bn.running_var)


def test_training_on_one_row_is_refused():
    with pytest.raises(ValueError):
        BatchNorm(3).forward(X[:1], training=True)


def test_gamma_and_beta_are_used():
    bn = BatchNorm(3)
    bn.gamma, bn.beta = np.full(3, 2.0), np.full(3, 5.0)
    out = bn.forward(X, True)
    assert out.mean(axis=0) == pytest.approx(np.full(3, 5.0)) and out.std(axis=0) == pytest.approx(np.full(3, 2.0), abs=1e-4)


def test_constant_values_do_not_divide_by_zero():
    assert np.isfinite(layer_norm(np.ones((2, 3)), np.ones(3), np.zeros(3))).all()


def test_input_is_not_changed():
    before = X.copy()
    BatchNorm(3).forward(X, True)
    layer_norm(X, np.ones(3), np.zeros(3))
    assert np.array_equal(X, before)


def test_init_std():
    assert init_std(50, "relu") == pytest.approx(0.2) and init_std(100, "tanh") == pytest.approx(0.1)
    with pytest.raises(ValueError):
        init_std(10, "rleu")
