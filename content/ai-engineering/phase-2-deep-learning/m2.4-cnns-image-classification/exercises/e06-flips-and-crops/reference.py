import numpy as np


def hflip(X):
    return np.asarray(X)[:, :, ::-1].copy()


def pad_and_crop(X, pad, offsets):
    X = np.asarray(X)
    N, H, W = X.shape
    if len(offsets) != N:
        raise ValueError("one offset per image")
    P = np.pad(X, ((0, 0), (pad, pad), (pad, pad)))
    out = np.empty_like(X)
    for i, (dy, dx) in enumerate(offsets):
        if not (0 <= dy <= 2 * pad and 0 <= dx <= 2 * pad):
            raise ValueError(f"offset {(dy, dx)} is outside 0..{2 * pad}")
        out[i] = P[i, dy:dy + H, dx:dx + W]
    return out


def random_offsets(n, pad, seed):
    rng = np.random.default_rng(seed)
    return [(int(a), int(b)) for a, b in rng.integers(0, 2 * pad + 1, size=(n, 2)).tolist()]


def augment(X, pad, seed, flip=True):
    X = np.asarray(X)
    N = X.shape[0]
    rng = np.random.default_rng(seed)
    flips = rng.random(N) < 0.5
    offsets = [(int(a), int(b)) for a, b in rng.integers(0, 2 * pad + 1, size=(N, 2)).tolist()]
    if not flip:
        flips = np.zeros(N, dtype=bool)
    Y = X.copy()
    Y[flips] = Y[flips][:, :, ::-1]
    return pad_and_crop(Y, pad, offsets), flips
