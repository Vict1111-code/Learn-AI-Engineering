import numpy as np


def one_hot(ids: list[int], V: int) -> np.ndarray:
    out = np.zeros((len(ids), V))
    out[np.arange(len(ids)), list(ids)] = 1.0
    return out


def rnn_forward(ids, E, Wx, Wh, b, h0=None) -> np.ndarray:
    """All hidden states, shape (len(ids), H)."""
    H = Wh.shape[0]
    h = np.zeros(H) if h0 is None else np.asarray(h0, dtype=float)
    states = []
    for i in ids:
        h = np.tanh(E[i] @ Wx + h @ Wh + b)
        states.append(h)
    return np.array(states).reshape(len(states), H)


def next_probs(h, Wy, by, temperature: float = 1.0) -> np.ndarray:
    scores = h @ Wy + by
    if temperature == 0:
        out = np.zeros_like(scores, dtype=float)
        out[int(np.argmax(scores))] = 1.0
        return out
    z = scores / temperature
    e = np.exp(z - z.max())
    return e / e.sum()


def sequence_loss(ids, E, Wx, Wh, b, Wy, by) -> float:
    if len(ids) < 2:
        raise ValueError("need at least two characters")
    states = rnn_forward(ids, E, Wx, Wh, b)
    losses = [-np.log(next_probs(states[t], Wy, by)[ids[t + 1]]) for t in range(len(ids) - 1)]
    return float(np.mean(losses))
