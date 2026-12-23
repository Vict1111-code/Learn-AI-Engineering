import torch
from torch import nn
from torch.utils.checkpoint import checkpoint


def saved_bytes(fn, exclude=()):
    raise NotImplementedError


class CheckpointedStack(nn.Module):
    def __init__(self, blocks, every):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


def best_segment(n):
    raise NotImplementedError
