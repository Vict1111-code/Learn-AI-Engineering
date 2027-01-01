def dense_params(n_in: int, n_out: int, bias: bool = True) -> int:
    return n_in * n_out                      # forgets the bias


def conv2d_params(c_in: int, c_out: int, k: int, bias: bool = True) -> int:
    raise NotImplementedError


def embedding_params(vocab: int, dim: int) -> int:
    raise NotImplementedError


def summary(sizes: list[int]) -> list[tuple]:
    raise NotImplementedError


def training_bytes(params: int, optimizer: str = "adam") -> int:
    raise NotImplementedError
