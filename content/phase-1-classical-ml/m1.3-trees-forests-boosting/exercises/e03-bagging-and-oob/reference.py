import numpy as np


def bootstrap_sample(n: int, seed: int):
    rng = np.random.default_rng(seed)
    in_bag = rng.integers(0, n, size=n)
    oob = np.setdiff1d(np.arange(n), in_bag)
    return in_bag, oob


def majority_vote(preds):
    preds = np.asarray(preds, int)
    k = preds.max() + 1
    out = np.empty(preds.shape[1], int)
    for j in range(preds.shape[1]):
        out[j] = np.argmax(np.bincount(preds[:, j], minlength=k))  # ties -> smallest
    return out


def oob_predictions(n: int, fit_predict, n_models: int, seed: int):
    votes = [[] for _ in range(n)]
    for m in range(n_models):
        in_bag, oob = bootstrap_sample(n, seed + m)
        if len(oob) == 0:
            continue
        pred = np.asarray(fit_predict(in_bag, oob), int)
        for idx, p in zip(oob, pred):
            votes[idx].append(int(p))
    out = np.full(n, -1, int)
    for i, v in enumerate(votes):
        if v:
            out[i] = int(np.argmax(np.bincount(v)))
    return out
