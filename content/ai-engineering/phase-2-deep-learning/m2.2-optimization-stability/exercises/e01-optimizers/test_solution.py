import numpy as np
import pytest
from solution import SGD, Adam, AdamW

# Weights after 20 steps in PyTorch 2.16 with float64: w (three numbers), then b.
PYTORCH = {
    "sgd": [0.3667104619, 0.01666474342, 2.715026798, 0.2845870221],
    "momentum": [-0.09433540994, 0.6122678942, 1.378142923, -0.209573179],
    "adam": [-0.1797714803, -0.2215493707, 1.990678972, -0.2112805302],
    "adam betas": [0.6636825097, -1.607108368, 2.787887479, 0.2067257729],
    "adamw": [-0.1773108129, 0.02487385849, 1.255995085, -0.1847997122],
}
MAKE = {
    "sgd": lambda: SGD(0.05),
    "momentum": lambda: SGD(0.05, momentum=0.9),
    "adam": lambda: Adam(0.1),
    "adam betas": lambda: Adam(0.02, betas=(0.8, 0.95)),
    "adamw": lambda: AdamW(0.1, weight_decay=0.2),
}


@pytest.mark.parametrize("name", MAKE)
def test_same_as_pytorch_after_20_steps(name):
    p, opt = {"w": np.array([1.0, -2.0, 3.0]), "b": np.array([0.5])}, MAKE[name]()
    for t in range(20):
        opt.step(p, {"w": np.array([1.0, 10.0, 0.1]) * p["w"] + (-1) ** t * 0.5, "b": 4 * p["b"] ** 3})
    assert [*p["w"], *p["b"]] == pytest.approx(PYTORCH[name], abs=1e-8)


def test_updates_in_place_and_leaves_gradients_alone():
    for opt in (SGD(0.1, 0.9), Adam(0.1), AdamW(0.1)):
        w, g = np.ones(3), np.array([1.0, 2.0, 3.0])
        opt.step({"w": w}, {"w": g})
        assert (w < 1).all() and g.tolist() == [1, 2, 3]


def test_first_adam_step_has_the_size_of_the_learning_rate():
    w = np.zeros(3)
    Adam(0.01).step({"w": w}, {"w": np.array([1e-4, 1.0, 1e4])})
    assert w == pytest.approx([-0.01] * 3, rel=1e-3)


def test_momentum_builds_up_speed():
    w, opt = np.zeros(1), SGD(1.0, momentum=0.9)
    for _ in range(300):
        before = w.copy()
        opt.step({"w": w}, {"w": np.ones(1)})
    assert before - w == pytest.approx([10], rel=1e-6)       # 1 / (1 - 0.9)


def test_adamw_shrinks_weights_even_without_a_gradient():
    w, opt = np.array([2.0, -4.0]), AdamW(0.1, weight_decay=0.5)
    opt.step({"w": w}, {"w": np.zeros(2)})
    assert w == pytest.approx([1.9, -3.8])


def test_two_optimizers_do_not_share_memory():
    a, b = np.zeros(1), np.zeros(1)
    one, two = SGD(1.0, 0.9), SGD(1.0, 0.9)
    one.step({"w": a}, {"w": np.ones(1)})
    one.step({"w": a}, {"w": np.ones(1)})
    two.step({"w": b}, {"w": np.ones(1)})
    assert b[0] == -1
