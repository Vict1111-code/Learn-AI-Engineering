import numpy as np
import pytest
from solution import best_match, cosine, odd_one_out, similarity_matrix, sentence_vector

# A tiny made-up table: dimension 0 is "buying", 1 is "moving things", 2 is "giving back", 3 is "food".
WORDS = ["buy", "purchase", "price", "delivery", "send", "return", "refund", "yam", "rice", "shoes"]
TABLE = np.array([
    [1.0, 0.1, 0.0, 0.0], [0.9, 0.2, 0.0, 0.0], [0.8, 0.0, 0.1, 0.1], [0.1, 1.0, 0.0, 0.0],
    [0.0, 0.9, 0.2, 0.0], [0.0, 0.2, 1.0, 0.0], [0.2, 0.0, 0.9, 0.0], [0.0, 0.0, 0.0, 1.0],
    [0.1, 0.0, 0.0, 0.9], [0.5, 0.3, 0.3, 0.0]])
VOCAB = {w: i for i, w in enumerate(WORDS)}


def test_cosine_basics():
    assert cosine(np.array([1.0, 0.0]), np.array([2.0, 0.0])) == pytest.approx(1.0)
    assert cosine(np.array([1.0, 0.0]), np.array([0.0, 3.0])) == pytest.approx(0.0)
    assert cosine(np.array([1.0, 1.0]), np.array([-1.0, -1.0])) == pytest.approx(-1.0)
    assert cosine(np.zeros(3), np.ones(3)) == 0.0


def test_similarity_matrix_is_symmetric_and_handles_zero_rows():
    E = np.array([[3.0, 4.0], [4.0, 3.0], [0.0, 0.0]])
    S = similarity_matrix(E)
    assert S.shape == (3, 3)
    assert np.allclose(S, S.T)
    assert S[0, 0] == pytest.approx(1.0) and S[0, 1] == pytest.approx(0.96)
    assert S[2].tolist() == [0.0, 0.0, 0.0]
    assert not np.isnan(S).any()


def test_similarity_matrix_matches_cosine():
    S = similarity_matrix(TABLE)
    assert S[VOCAB["buy"], VOCAB["refund"]] == pytest.approx(cosine(TABLE[0], TABLE[6]))


def test_sentence_vector_skips_unknown_words():
    v = sentence_vector(["i", "want", "to", "buy", "shoes"], TABLE, VOCAB)
    assert np.allclose(v, (TABLE[0] + TABLE[9]) / 2)
    assert sentence_vector(["abeg", "wetin"], TABLE, VOCAB).tolist() == [0.0, 0.0, 0.0, 0.0]


def test_best_match_finds_the_question():
    questions = [["how", "much", "is", "delivery"], ["can", "i", "return", "it", "refund"], ["price", "of", "shoes"]]
    assert best_match(["i", "would", "love", "to", "purchase"], questions, TABLE, VOCAB)[0] == 2
    index, score = best_match(["send", "it", "to", "enugu"], questions, TABLE, VOCAB)
    assert index == 0 and 0.9 < score <= 1.0


def test_best_match_with_nothing_known_is_zero_and_first():
    questions = [["delivery"], ["refund"]]
    assert best_match(["abeg"], questions, TABLE, VOCAB) == (0, 0.0)


def test_odd_one_out():
    assert odd_one_out(["buy", "purchase", "price", "yam"], TABLE, VOCAB) == "yam"
    assert odd_one_out(["yam", "rice", "refund", "unknownword"], TABLE, VOCAB) == "refund"


def test_odd_one_out_needs_three_known_words():
    with pytest.raises(ValueError):
        odd_one_out(["yam", "rice", "abeg"], TABLE, VOCAB)
