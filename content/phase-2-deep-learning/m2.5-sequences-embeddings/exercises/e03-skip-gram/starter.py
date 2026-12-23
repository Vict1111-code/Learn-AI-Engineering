import torch
import torch.nn.functional as F
from torch import nn


class SkipGram(nn.Module):
    def __init__(self, vocab, dim):
        super().__init__()
        raise NotImplementedError

    def forward(self, c, pos, neg):
        raise NotImplementedError


def subsample_mask(ids, counts, t, generator):
    raise NotImplementedError


def train_skipgram(pairs, counts, dim, steps, batch=256, k=5, lr=0.01, seed=0):
    raise NotImplementedError
