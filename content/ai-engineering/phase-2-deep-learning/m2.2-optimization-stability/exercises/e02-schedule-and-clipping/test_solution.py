import numpy as np
import pytest
from solution import clip_by_norm, lr_at

G = {"w": np.array([[3.0, 0.0], [0.0, 0.0]]), "b": np.array([4.0])}


def test_warmup_is_a_straight_line():
    assert [lr_at(s, 1.0, 4, 20) for s in range(4)] == pytest.approx([0.25, 0.5, 0.75, 1.0])


def test_cosine_from_top_to_bottom():
    assert lr_at(10, 0.2, 10, 110, 0.02) == pytest.approx(0.2)
    assert lr_at(60, 0.2, 10, 110, 0.02) == pytest.approx(0.11)
    assert lr_at(35, 0.2, 10, 110, 0.02) == pytest.approx(0.02 + 0.09 * (1 + np.cos(np.pi / 4)))


def test_after_the_end_it_stays_at_the_minimum():
    assert lr_at(110, 0.2, 10, 110, 0.02) == 0.02 and lr_at(9999, 0.2, 10, 110) == 0


def test_no_warmup():
    assert lr_at(0, 0.1, 0, 10) == pytest.approx(0.1)


def test_never_above_the_maximum_and_falls_after_warmup():
    lrs = [lr_at(s, 0.3, 50, 500) for s in range(500)]
    assert max(lrs) == pytest.approx(0.3) and min(lrs) > 0
    assert all(a >= b for a, b in zip(lrs[50:], lrs[51:]))


def test_impossible_warmup_is_refused():
    with pytest.raises(ValueError):
        lr_at(0, 0.1, 10, 10)


def test_one_norm_for_all_arrays():
    clipped, norm = clip_by_norm(G, 1.0)
    assert norm == pytest.approx(5)
    assert clipped["w"][0, 0] == pytest.approx(0.6) and clipped["b"][0] == pytest.approx(0.8)


def test_direction_is_kept():
    clipped, _ = clip_by_norm({"w": np.array([100.0, 1.0])}, 1.0)
    assert clipped["w"][0] / clipped["w"][1] == pytest.approx(100)


def test_small_and_zero_gradients_are_untouched():
    clipped, norm = clip_by_norm(G, 10)
    assert np.array_equal(clipped["w"], G["w"]) and norm == 5
    zero, norm = clip_by_norm({"w": np.zeros(3)}, 1.0)
    assert norm == 0 and not zero["w"].any()


def test_input_is_not_changed():
    clip_by_norm(G, 0.1)
    assert G["w"][0, 0] == 3 and G["b"][0] == 4


def test_broken_gradients_are_reported():
    for bad in (np.nan, np.inf):
        with pytest.raises(ValueError):
            clip_by_norm({"w": np.array([1.0, bad])}, 1.0)
