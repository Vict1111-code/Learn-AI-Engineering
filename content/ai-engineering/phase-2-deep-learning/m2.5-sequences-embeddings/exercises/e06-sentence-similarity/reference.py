import numpy as np


def cosine(u: np.ndarray, v: np.ndarray) -> float:
    u, v = np.asarray(u, dtype=float), np.asarray(v, dtype=float)
    nu, nv = np.linalg.norm(u), np.linalg.norm(v)
    if nu == 0 or nv == 0:
        return 0.0
    return float(u @ v / (nu * nv))


def similarity_matrix(E: np.ndarray) -> np.ndarray:
    E = np.asarray(E, dtype=float)
    lengths = np.linalg.norm(E, axis=1, keepdims=True)
    unit = np.divide(E, lengths, out=np.zeros_like(E), where=lengths > 0)
    return unit @ unit.T


def sentence_vector(tokens: list[str], table: np.ndarray, vocab: dict[str, int]) -> np.ndarray:
    """The mean of the rows of the known tokens, or zeros."""
    rows = [vocab[t] for t in tokens if t in vocab]
    if not rows:
        return np.zeros(table.shape[1])
    return np.asarray(table, dtype=float)[rows].mean(axis=0)


def best_match(tokens: list[str], questions: list[list[str]], table: np.ndarray, vocab: dict[str, int]) -> tuple[int, float]:
    message = sentence_vector(tokens, table, vocab)
    scores = [cosine(message, sentence_vector(q, table, vocab)) for q in questions]
    best = int(np.argmax(scores))                 # argmax returns the first of equal values
    return best, scores[best]


def odd_one_out(words: list[str], table: np.ndarray, vocab: dict[str, int]) -> str:
    known = [w for w in words if w in vocab]
    if len(known) < 3:
        raise ValueError("need at least 3 known words")
    vectors = np.asarray(table, dtype=float)[[vocab[w] for w in known]]
    scores = []
    for i in range(len(known)):
        others = np.delete(vectors, i, axis=0).mean(axis=0)
        scores.append(cosine(vectors[i], others))
    return known[int(np.argmin(scores))]
