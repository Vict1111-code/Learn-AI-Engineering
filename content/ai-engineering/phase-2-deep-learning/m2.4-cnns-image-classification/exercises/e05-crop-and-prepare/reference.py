import numpy as np


def to_gray(img):
    img = np.asarray(img, dtype=float)
    return img[..., 0] * 0.299 + img[..., 1] * 0.587 + img[..., 2] * 0.114


def square_box(box, shape):
    x, y, w, h = box
    if w < 1 or h < 1:
        raise ValueError("the box is empty")
    H, W = int(shape[0]), int(shape[1])
    side = int(min(max(w, h), H, W))
    cx, cy = x + w / 2, y + h / 2
    x0 = int(round(cx - side / 2))
    y0 = int(round(cy - side / 2))
    x0 = min(max(x0, 0), W - side)
    y0 = min(max(y0, 0), H - side)
    return x0, y0, side


def resize_nearest(gray, size):
    gray = np.asarray(gray)
    H, W = gray.shape
    rows = np.arange(size) * H // size
    cols = np.arange(size) * W // size
    return gray[rows[:, None], cols[None, :]]


def prepare(img, box, size=48):
    gray = to_gray(img)
    x0, y0, side = square_box(box, gray.shape)
    crop = gray[y0:y0 + side, x0:x0 + side]
    return (resize_nearest(crop, size) / 255.0).astype(np.float32)
