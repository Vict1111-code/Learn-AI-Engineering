import numpy as np

# Measured: params (embedding table included) and validation loss, all trained on the same 1,228,800 tokens.
RUNS = {
    "params": np.array([156_320, 362_816, 725_664, 1_315_968, 2_557_632], dtype=float),
    "loss": np.array([5.2416, 4.8197, 4.5923, 4.5191, 4.4256]),
}
# Hoffmann et al. 2022 (Chinchilla), approach 3, and the replication by Besiroglu et al. 2024 (Epoch AI).
CHINCHILLA = dict(E=1.6934, A=406.4, B=410.7, alpha=0.3392, beta=0.2849)
REPLICATION = dict(E=1.8172, A=482.01, B=2085.43, alpha=0.3478, beta=0.3658)


def fit_offset_law(n, loss):
    raise NotImplementedError


def fit_pure_law(n, loss):
    raise NotImplementedError


def predict(params, n):
    raise NotImplementedError


def leave_last_out(n, loss, fit):
    raise NotImplementedError


def chinchilla_loss(n, tokens, c):
    raise NotImplementedError


def best_split(flops, c):
    raise NotImplementedError
