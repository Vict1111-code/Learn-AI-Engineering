import warnings

import numpy as np
import pytest
from solution import analogy, embed, nearest, ppmi


@pytest.fixture(autouse=True)
def warnings_are_errors():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        yield


def test_ppmi_on_paper():
    M = ppmi(np.array([[0.0, 4], [4, 2]]))
    assert M == pytest.approx(np.array([[0, np.log(4 * 10 / 24)], [np.log(4 * 10 / 24), 0]]))


def test_independent_words_have_no_information():
    assert ppmi(np.outer([1.0, 2, 3], [4.0, 5, 6])) == pytest.approx(np.zeros((3, 3)), abs=1e-12)


def test_ppmi_with_an_empty_row():
    M = ppmi(np.array([[0.0, 0, 0], [0, 0, 5], [0, 5, 0]]))
    assert np.isfinite(M).all() and not M[0].any() and M[1, 2] == pytest.approx(np.log(2))


def test_frequent_words_do_not_win():
    # word 0 ("the") stands near everything; 1 and 2 belong together
    C = np.array([[0, 90, 90, 900.0], [90, 0, 30, 1], [90, 30, 0, 1], [900, 1, 1, 0]])
    M = ppmi(C)
    assert C[1].argmax() == 0 and M[1].argmax() == 2


def test_embed_shape_and_reconstruction():
    M = np.array([[2.0, 1, 0], [1, 2, 0], [0, 0, 1]])
    assert embed(M, 2).shape == (3, 2)
    E = embed(M, 3)
    assert E @ E.T == pytest.approx(M)                 # true for a symmetric matrix with no negative eigenvalues


E = np.array([[1.0, 0], [10, 1], [0, 1], [-1, 0], [0, 0]])


def test_nearest_uses_the_direction_not_the_length():
    assert nearest(E, 0, 1) == [1]
    assert nearest(E, 0, 4) == [1, 2, 4, 3]


def test_nearest_never_returns_itself():
    assert 2 not in nearest(E, 2, 10) and len(nearest(E, 2, 10)) == 4


def test_analogy():
    #          man      king     woman    queen    apple
    W = np.array([[1.0, 0, 0], [1, 1, 0], [1, 0, 1], [1, 1, 1], [-1, 0, 0]])
    assert analogy(W, 0, 1, 2) == [3]


def test_analogy_never_returns_the_question():
    W = np.array([[1.0, 0.1], [1, 0], [1, 0.05], [0, 1]])
    assert analogy(W, 0, 1, 2) == [3]


def test_input_is_not_changed():
    before = E.copy()
    nearest(E, 0, 2)
    analogy(E, 0, 1, 2)
    assert np.array_equal(E, before)
