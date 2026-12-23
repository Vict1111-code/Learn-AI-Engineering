import torch
from torch import nn


def rnn_step(x, h, Wx, Wh, b):
    raise NotImplementedError


def get_batch(data, T, B, generator):
    raise NotImplementedError


class CharRNN(nn.Module):
    def __init__(self, vocab, dim, hidden):
        super().__init__()
        raise NotImplementedError

    def forward(self, x, h=None):
        raise NotImplementedError


def generate(model, start, n, temperature, generator):
    raise NotImplementedError
