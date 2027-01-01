def dense_params(n_in: int, n_out: int, bias: bool = True) -> int:
    return n_in * n_out + (n_out if bias else 0)


def conv2d_params(c_in: int, c_out: int, k: int, bias: bool = True) -> int:
    return c_out * (c_in * k * k + (1 if bias else 0))


def embedding_params(vocab: int, dim: int) -> int:
    return vocab * dim


def summary(sizes: list[int]) -> list[tuple]:
    if len(sizes) < 2 or min(sizes) < 1:
        raise ValueError("need at least an input and an output size, all at least 1")
    rows = [(f"dense_{i}", n_out, dense_params(n_in, n_out)) for i, (n_in, n_out) in enumerate(zip(sizes, sizes[1:]), start=1)]
    return rows + [("total", None, sum(r[2] for r in rows))]


def training_bytes(params: int, optimizer: str = "adam") -> int:
    states = {"sgd": 0, "momentum": 4, "adam": 8}
    if optimizer not in states:
        raise ValueError(f"unknown optimizer {optimizer}")
    return params * (4 + 4 + states[optimizer])
