import math


class Value:
    def __init__(self, data, inputs=(), backward=None):
        self.data = float(data)
        self.grad = 0.0
        self._inputs = inputs            # the values this one was computed from
        self._backward = backward        # a function that passes self.grad on to the inputs

    def __repr__(self):
        return f"Value(data={self.data:.4g}, grad={self.grad:.4g})"

    def __add__(self, other):
        raise NotImplementedError

    # __mul__, __pow__, exp, log, tanh, relu, sigmoid ...
    # Then define the rest with these: __neg__, __sub__, __truediv__, __radd__, __rmul__, __rsub__, __rtruediv__

    def backward(self):
        raise NotImplementedError
