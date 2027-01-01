def broadcast_shape(a, b):
    if len(a) != len(b):
        raise ValueError("different number of dimensions")      # but NumPy pads on the left
    return tuple(max(x, y) for x, y in zip(a, b))


def reshape_shape(shape, new):
    raise NotImplementedError


def matmul_shape(a, b):
    raise NotImplementedError


def is_silent_broadcast(a, b):
    raise NotImplementedError
