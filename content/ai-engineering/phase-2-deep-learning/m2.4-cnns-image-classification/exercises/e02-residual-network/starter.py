import torch
from torch import nn


class ResidualBlock(nn.Module):
    def __init__(self, in_channels, out_channels, stride=1):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


class SmallResNet(nn.Module):
    def __init__(self, in_channels, classes, widths=(16, 32, 64)):
        super().__init__()
        raise NotImplementedError

    def forward(self, x):
        raise NotImplementedError


def count_parameters(model):
    raise NotImplementedError
