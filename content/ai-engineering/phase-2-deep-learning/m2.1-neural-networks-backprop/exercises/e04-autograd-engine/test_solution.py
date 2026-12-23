import math

import pytest
from solution import Value

FUNCTIONS = {
    "polynomial": (lambda a, b, c: a * a * a - 2 * a * b + c, (1.5, -2.0, 0.5)),
    "used twice": (lambda a, b, c: (a + b) * (a - c) + a, (2.0, 3.0, -1.0)),
    "division": (lambda a, b, c: a / b + 3 / c - 1 / (a * c), (1.2, -0.7, 2.5)),
    "powers": (lambda a, b, c: (a ** 2 + b ** 2 + c ** 2) ** 0.5, (1.0, -2.0, 2.0)),
    "exp and log": (lambda a, b, c: (a.exp() + b.exp() + c.exp()).log(), (0.1, 1.3, -0.4)),
    "tanh neuron": (lambda a, b, c: (a * 0.8 - b * 1.7 + c).tanh(), (0.5, 0.2, 0.3)),
    "relu both ways": (lambda a, b, c: (a * b).relu() + (b * c).relu() * 2 + (a - a).relu(), (-1.0, 2.0, 3.0)),
    "log loss": (lambda a, b, c: -((a * b + c).sigmoid().log()), (0.7, -1.1, 0.2)),
    "deep reuse": (lambda a, b, c: ((a * b).tanh() + (a * b)) * ((a * b).tanh() - c), (0.6, 0.9, 0.4)),
    "small network": (lambda a, b, c: (((a * b + c).tanh() * 1.5 - (b - c).relu() * a).sigmoid() - 1) ** 2, (0.4, 1.6, -0.3)),
}
# Results of the same functions in PyTorch 2.16 with float64: the value, then the gradient for a, b and c.
PYTORCH = {
    "polynomial": (9.875, (10.75, -3, 1)),
    "used twice": (17, (9, 3, -5)),
    "division": (-0.8476190476, (-1.150793651, -2.448979592, -0.3466666667)),
    "powers": (3, (0.3333333333, -0.6666666667, 0.6666666667)),
    "exp and log": (1.694658753, (0.2029777822, 0.6739099696, 0.1231122481)),
    "tanh neuron": (0.3452140341, (0.7046618165, -1.49740636, 0.8808272706)),
    "relu both ways": (12, (0, 6, 4)),
    "log loss": (1.018221511, (0.7026394927, -0.4471342226, -0.6387631751)),
    "deep reuse": (0.09605545062, (0.8507789413, 0.5671859609, -1.032987967)),
    "small network": (0.3212558145, (-0.06753092174, -0.03775820641, -0.4840710675)),
}


@pytest.mark.parametrize("name", FUNCTIONS)
def test_same_as_pytorch(name):
    f, x = FUNCTIONS[name]
    leaves = [Value(v) for v in x]
    out = f(*leaves)
    out.backward()
    value, grads = PYTORCH[name]
    assert out.data == pytest.approx(value, abs=1e-9)
    assert [v.grad for v in leaves] == pytest.approx(grads, abs=1e-8)


def test_plain_numbers_on_both_sides():
    a = Value(4.0)
    assert [(2 + a).data, (a + 2).data, (2 - a).data, (a - 2).data, (2 * a).data, (a / 2).data, (2 / a).data] == [6, 6, -2, 2, 8, 2, 0.5]


def test_a_value_times_itself():
    a = Value(3.0)
    (a * a).backward()
    assert a.grad == 6


def test_leaf_gradients_add_up_over_two_backward_calls():
    a = Value(2.0)
    (a * 3).backward()
    (a * 5).backward()
    assert a.grad == 8


def test_calling_backward_twice_on_one_result_doubles_only_the_leaves():
    a = Value(2.0)
    b = a * 3
    c = b * b
    c.backward()
    c.backward()
    assert (c.grad, b.grad, a.grad) == (1, 12, 72)


def test_values_that_were_not_used_get_nothing():
    a, b = Value(1.0), Value(1.0)
    (a * 2).backward()
    assert b.grad == 0


def test_long_chain():
    chain = [Value(1.0)]
    for _ in range(2000):
        chain.append(chain[-1] + 0.001)
    try:
        chain[-1].backward()
        assert chain[0].grad == 1 and chain[-1].data == pytest.approx(3)
    finally:
        while chain:                 # newest first: freeing 2,000 nested objects at once can crash the browser's Python
            chain.pop()


def test_shared_values_are_visited_once():
    x = a = Value(1.0)
    for _ in range(60):              # 2**60 paths, but only 60 values
        x = x + x
    x.backward()
    assert a.grad == 2.0 ** 60


def test_sigmoid_survives_large_inputs():
    a = Value(-1000.0)
    a.sigmoid().backward()
    assert math.isfinite(a.grad)


def test_one_neuron_learns():
    w, b = Value(0.0), Value(0.0)
    for _ in range(200):
        loss = sum((w * x + b - (2 * x - 1)) ** 2 for x in (-1.0, 0.0, 1.0, 2.0)) / 4
        w.grad = b.grad = 0.0
        loss.backward()
        w.data -= 0.1 * w.grad
        b.data -= 0.1 * b.grad
    assert (w.data, b.data) == (pytest.approx(2, abs=1e-3), pytest.approx(-1, abs=1e-3))
