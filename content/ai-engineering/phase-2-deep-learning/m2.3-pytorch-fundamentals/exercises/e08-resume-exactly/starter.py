import json

import numpy as np


def new_state(n_features, seed=0):
    return {"w": np.zeros(n_features), "velocity": np.zeros(n_features), "step": 0,
            "rng": np.random.default_rng(seed).bit_generator.state}


def train(state, X, y, steps, lr=0.05, momentum=0.9, batch_size=8):
    raise NotImplementedError


def to_json(state):
    return json.dumps({"w": state["w"].tolist(), "step": state["step"]})   # forgets half the state


def from_json(text):
    raise NotImplementedError
