import numpy as np


def one_hot(ids: list[int], V: int) -> np.ndarray:
    raise NotImplementedError


def rnn_forward(ids, E, Wx, Wh, b, h0=None) -> np.ndarray:
    """All hidden states, shape (len(ids), H)."""
    raise NotImplementedError


def next_probs(h, Wy, by, temperature: float = 1.0) -> np.ndarray:
    raise NotImplementedError


def sequence_loss(ids, E, Wx, Wh, b, Wy, by) -> float:
    raise NotImplementedError
