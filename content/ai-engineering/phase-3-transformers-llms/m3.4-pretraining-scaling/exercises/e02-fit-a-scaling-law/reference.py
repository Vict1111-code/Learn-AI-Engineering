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
    n, loss = np.asarray(n, float), np.asarray(loss, float)
    best = None
    for E in np.linspace(0, loss.min() * 0.9999, 3000):
        slope, intercept = np.polyfit(np.log(n), np.log(loss - E), 1)
        A, alpha = np.exp(intercept), -slope
        error = ((E + A * n ** -alpha - loss) ** 2).sum()
        if best is None or error < best[0]:
            best = (error, E, A, alpha)
    return best[1:]


def fit_pure_law(n, loss):
    slope, intercept = np.polyfit(np.log(n), np.log(loss), 1)
    return np.exp(intercept), -slope


def predict(params, n):
    n = np.asarray(n, float)
    if len(params) == 3:
        E, A, alpha = params
        return E + A * n ** -alpha
    A, alpha = params
    return A * n ** -alpha


def leave_last_out(n, loss, fit):
    order = np.argsort(n)
    n, loss = np.asarray(n, float)[order], np.asarray(loss, float)[order]
    return float(predict(fit(n[:-1], loss[:-1]), n[-1]) - loss[-1])


def chinchilla_loss(n, tokens, c):
    return c["E"] + c["A"] / np.asarray(n, float) ** c["alpha"] + c["B"] / np.asarray(tokens, float) ** c["beta"]


def best_split(flops, c):
    n = np.logspace(6, 14, 20001)
    tokens = flops / (6 * n)
    i = int(np.argmin(chinchilla_loss(n, tokens, c)))
    return float(n[i]), float(tokens[i])
