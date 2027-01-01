import numpy as np


def to_gray(img):
    return np.asarray(img, dtype=float).mean(axis=2)          # equal weights are not what the camera model wants


def square_box(box, shape):
    raise NotImplementedError


def resize_nearest(gray, size):
    raise NotImplementedError


def prepare(img, box, size=48):
    raise NotImplementedError
