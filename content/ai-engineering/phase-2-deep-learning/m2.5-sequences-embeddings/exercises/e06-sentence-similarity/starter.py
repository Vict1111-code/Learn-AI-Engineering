import numpy as np


def cosine(u: np.ndarray, v: np.ndarray) -> float:
    raise NotImplementedError


def similarity_matrix(E: np.ndarray) -> np.ndarray:
    raise NotImplementedError


def sentence_vector(tokens: list[str], table: np.ndarray, vocab: dict[str, int]) -> np.ndarray:
    """The mean of the rows of the known tokens, or zeros."""
    raise NotImplementedError


def best_match(tokens: list[str], questions: list[list[str]], table: np.ndarray, vocab: dict[str, int]) -> tuple[int, float]:
    raise NotImplementedError


def odd_one_out(words: list[str], table: np.ndarray, vocab: dict[str, int]) -> str:
    raise NotImplementedError
