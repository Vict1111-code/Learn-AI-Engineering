import numpy as np


def output_size(size, kernel, stride=1, padding=0):
    room = size + 2 * padding - kernel
    if room < 0:
        raise ValueError(f"a kernel of {kernel} does not fit into {size} pixels with padding {padding}")
    return room // stride + 1


def conv2d(x, W, b, stride=1, padding=0):
    K, _, h, w = W.shape
    H, V = output_size(x.shape[1], h, stride, padding), output_size(x.shape[2], w, stride, padding)
    x = np.pad(x, ((0, 0), (padding, padding), (padding, padding)))
    out = np.empty((K, H, V))
    for i in range(H):
        for j in range(V):
            patch = x[:, i * stride:i * stride + h, j * stride:j * stride + w]
            out[:, i, j] = (W * patch).sum(axis=(1, 2, 3)) + b
    return out


def max_pool2d(x, size):
    C, H, W = x.shape
    h, w = H // size, W // size
    return x[:, :h * size, :w * size].reshape(C, h, size, w, size).max(axis=(2, 4))


def receptive_field(layers):
    field, jump = 1, 1
    for kernel, stride in layers:
        field += (kernel - 1) * jump
        jump *= stride
    return field
