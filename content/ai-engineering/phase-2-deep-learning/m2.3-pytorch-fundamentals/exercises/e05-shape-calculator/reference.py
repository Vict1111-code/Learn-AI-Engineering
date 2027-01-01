from math import prod


def broadcast_shape(a, b):
    a, b = tuple(a), tuple(b)
    n = max(len(a), len(b))
    a = (1,) * (n - len(a)) + a
    b = (1,) * (n - len(b)) + b
    out = []
    for x, y in zip(a, b):
        if x == y:
            out.append(x)
        elif x == 1:
            out.append(y)
        elif y == 1:
            out.append(x)
        else:
            raise ValueError(f"sizes {x} and {y} do not fit")
    return tuple(out)


def reshape_shape(shape, new):
    total = prod(shape)
    new = tuple(new)
    if new.count(-1) > 1:
        raise ValueError("only one -1 is allowed")
    if -1 in new:
        known = prod(s for s in new if s != -1)
        if known == 0 or total % known:
            raise ValueError("cannot infer the -1")
        new = tuple(total // known if s == -1 else s for s in new)
    if prod(new) != total:
        raise ValueError(f"cannot reshape {total} elements into {new}")
    return new


def matmul_shape(a, b):
    a, b = tuple(a), tuple(b)
    if len(a) < 2 or len(b) < 2:
        raise ValueError("matmul_shape needs at least 2 dimensions")
    if a[-1] != b[-2]:
        raise ValueError(f"inner sizes {a[-1]} and {b[-2]} differ")
    return broadcast_shape(a[:-2], b[:-2]) + (a[-2], b[-1])


def is_silent_broadcast(a, b):
    a, b = tuple(a), tuple(b)
    if a == b or prod(a) != prod(b):
        return False
    try:
        out = broadcast_shape(a, b)
    except ValueError:
        return False
    return prod(out) > prod(a)
