import copy
import json

import numpy as np


def new_state(n_features, seed=0):
    return {"w": np.zeros(n_features), "velocity": np.zeros(n_features), "step": 0,
            "rng": np.random.default_rng(seed).bit_generator.state}


def train(state, X, y, steps, lr=0.05, momentum=0.9, batch_size=8):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(y)
    w = np.array(state["w"], dtype=float, copy=True)
    v = np.array(state["velocity"], dtype=float, copy=True)
    rng = np.random.default_rng()
    rng.bit_generator.state = copy.deepcopy(state["rng"])
    for _ in range(steps):
        idx = rng.permutation(n)[:batch_size]
        Xb, yb = X[idx], y[idx]
        g = 2 * Xb.T @ (Xb @ w - yb) / batch_size
        v = momentum * v + g
        w = w - lr * v
    return {"w": w, "velocity": v, "step": int(state["step"]) + steps, "rng": rng.bit_generator.state}


def to_json(state):
    return json.dumps({"w": [float(x) for x in state["w"]],
                       "velocity": [float(x) for x in state["velocity"]],
                       "step": int(state["step"]), "rng": state["rng"]})


def from_json(text):
    d = json.loads(text)
    return {"w": np.array(d["w"], dtype=float), "velocity": np.array(d["velocity"], dtype=float),
            "step": int(d["step"]), "rng": d["rng"]}
