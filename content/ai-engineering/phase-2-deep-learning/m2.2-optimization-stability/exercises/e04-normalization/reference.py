import numpy as np


def layer_norm(X, gamma, beta, eps=1e-5):
    mean, var = X.mean(axis=1, keepdims=True), X.var(axis=1, keepdims=True)
    return (X - mean) / np.sqrt(var + eps) * gamma + beta


class BatchNorm:
    def __init__(self, features, momentum=0.1, eps=1e-5):
        self.gamma, self.beta = np.ones(features), np.zeros(features)
        self.running_mean, self.running_var = np.zeros(features), np.ones(features)
        self.momentum, self.eps = momentum, eps

    def forward(self, X, training):
        if training:
            if len(X) < 2:
                raise ValueError("batch norm needs more than one row while training")
            mean, var, k = X.mean(axis=0), X.var(axis=0), self.momentum
            self.running_mean = (1 - k) * self.running_mean + k * mean
            self.running_var = (1 - k) * self.running_var + k * X.var(axis=0, ddof=1)
        else:
            mean, var = self.running_mean, self.running_var
        return (X - mean) / np.sqrt(var + self.eps) * self.gamma + self.beta


def init_std(n_in, activation):
    gain = {"relu": 2.0, "tanh": 1.0, "linear": 1.0}
    if activation not in gain:
        raise ValueError(f"unknown activation: {activation}")
    return float(np.sqrt(gain[activation] / n_in))
