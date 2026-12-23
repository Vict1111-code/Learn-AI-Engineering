"""The copying task: a random sequence, and then the same sequence again.

batch(n, length, generator) returns
    x: (n, 2 * length - 1) symbols, the input
    y: (n, length - 1) symbols, the right answers for the LAST length - 1 positions of the output
"""
import torch

SYMBOLS = 50


def batch(n, length, generator):
    if not 2 <= length <= SYMBOLS:
        raise ValueError(f"length must be between 2 and {SYMBOLS}")
    first = torch.rand(n, SYMBOLS, generator=generator).argsort(1)[:, :length]     # no symbol twice
    return torch.cat([first, first], 1)[:, :-1], first[:, 1:]


if __name__ == "__main__":
    x, y = batch(1, 5, torch.Generator().manual_seed(0))
    print("input  ", x[0].tolist())
    print("answers", y[0].tolist(), "for the last 4 positions")
