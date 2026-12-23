import torch
from torch import nn


def split_sizes(batch, limit):
    raise NotImplementedError


def accumulated_step(model, optimizer, loss_fn, X, y, limit, clip=None):
    raise NotImplementedError


def safe_to_accumulate(model):
    raise NotImplementedError
