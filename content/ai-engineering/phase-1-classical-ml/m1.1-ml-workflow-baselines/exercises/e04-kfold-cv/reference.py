import numpy as np


def kfold_indices(n: int, k: int, seed: int):
    if k < 2 or k > n:
        raise ValueError("need 2 <= k <= n")
    perm = np.random.default_rng(seed).permutation(n)
    folds = np.array_split(perm, k)
    out = []
    for i, val in enumerate(folds):
        train = np.concatenate([f for j, f in enumerate(folds) if j != i])
        out.append((np.sort(train), np.sort(val)))
    return out


def cross_validate(evaluate, n: int, k: int, seed: int) -> dict:
    scores = [float(evaluate(tr, va)) for tr, va in kfold_indices(n, k, seed)]
    return {"scores": scores, "mean": float(np.mean(scores)), "std": float(np.std(scores))}
