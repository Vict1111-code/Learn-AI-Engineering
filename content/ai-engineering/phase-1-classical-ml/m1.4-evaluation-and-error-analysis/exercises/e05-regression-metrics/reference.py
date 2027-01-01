import numpy as np


def _arr(y, pred):
    return np.asarray(y, dtype=float), np.asarray(pred, dtype=float)


def mse(y, pred):
    y, pred = _arr(y, pred)
    return float(np.mean((y - pred) ** 2))


def rmse(y, pred):
    return float(np.sqrt(mse(y, pred)))


def mae(y, pred):
    y, pred = _arr(y, pred)
    return float(np.mean(np.abs(y - pred)))


def r2(y, pred):
    y, pred = _arr(y, pred)
    ss_res = np.sum((y - pred) ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    if ss_tot == 0:
        return 1.0 if ss_res == 0 else 0.0
    return float(1 - ss_res / ss_tot)


def _block(y, p):
    return {"mse": mse(y, p), "rmse": rmse(y, p), "mae": mae(y, p), "r2": r2(y, p)}


def train_test_report(y_tr, p_tr, y_te, p_te):
    train, test = _block(y_tr, p_tr), _block(y_te, p_te)
    return {"train": train, "test": test, "r2_gap": train["r2"] - test["r2"]}
