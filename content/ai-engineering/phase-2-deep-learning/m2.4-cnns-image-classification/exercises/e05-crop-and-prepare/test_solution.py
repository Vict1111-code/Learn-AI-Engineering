import numpy as np
import pytest
from solution import prepare, resize_nearest, square_box, to_gray


def photo(h=120, w=160):
    img = np.zeros((h, w, 3), dtype=np.uint8)
    img[..., 1] = 60                                     # dull green background
    return img


def test_gray_weights():
    img = np.array([[[255, 0, 0], [0, 255, 0], [0, 0, 255], [10, 20, 30]]], dtype=np.uint8)
    g = to_gray(img)
    assert g.shape == (1, 4)
    assert g[0] == pytest.approx([0.299 * 255, 0.587 * 255, 0.114 * 255, 0.299 * 10 + 0.587 * 20 + 0.114 * 30])


def test_square_inside_and_centred():
    assert square_box((50, 30, 40, 20), (120, 160)) == (50, 20, 40)
    x0, y0, side = square_box((50, 30, 40, 20), (120, 160, 3))
    assert all(isinstance(v, int) for v in (x0, y0, side))


def test_square_slides_back_inside():
    assert square_box((140, 100, 30, 30), (120, 160)) == (130, 90, 30)    # sticks out right and bottom
    assert square_box((-5, -8, 20, 10), (120, 160)) == (0, 0, 20)
    assert square_box((0, 0, 300, 50), (120, 160)) == (40, 0, 120)        # larger than the photo


def test_square_refuses_empty_box():
    with pytest.raises(ValueError):
        square_box((10, 10, 0, 5), (120, 160))


def test_resize_nearest():
    g = np.arange(16).reshape(4, 4)
    assert resize_nearest(g, 2).tolist() == [[0, 2], [8, 10]]
    assert resize_nearest(g, 8).shape == (8, 8)
    assert resize_nearest(g, 8)[7, 7] == 15 and resize_nearest(g, 8)[0, 1] == 0


def test_prepare_output_is_what_the_cnn_expects():
    img = photo()
    img[40:80, 60:100] = [200, 220, 90]                   # the leaf
    out = prepare(img, (60, 40, 40, 40))
    assert out.shape == (48, 48) and out.dtype == np.float32
    assert 0.0 <= out.min() and out.max() <= 1.0
    leaf = (0.299 * 200 + 0.587 * 220 + 0.114 * 90) / 255
    assert out[24, 24] == pytest.approx(leaf, rel=1e-6)
    assert np.allclose(out, leaf)                          # the crop holds only the leaf


def test_prepare_does_not_change_the_photo():
    img = photo()
    before = img.copy()
    prepare(img, (10, 10, 30, 50), size=32)
    assert np.array_equal(img, before)
