import torch
from torch import nn


def split_sizes(batch, limit):
    pieces = -(-batch // limit)
    small, larger = divmod(batch, pieces)
    return [small + 1] * larger + [small] * (pieces - larger)


def accumulated_step(model, optimizer, loss_fn, X, y, limit, clip=None):
    sizes = split_sizes(len(X), limit)
    optimizer.zero_grad()
    total = 0.0
    for x_part, y_part in zip(X.split(sizes), y.split(sizes)):
        loss = loss_fn(model(x_part), y_part) * (len(x_part) / len(X))      # its share of the whole mean
        loss.backward()                                                     # frees the activations of this piece
        total += loss.item()
    if clip is not None:
        torch.nn.utils.clip_grad_norm_(model.parameters(), clip)
    optimizer.step()
    return total


def safe_to_accumulate(model):
    kinds = (nn.BatchNorm1d, nn.BatchNorm2d, nn.BatchNorm3d)
    return not any(isinstance(m, kinds) and m.training for m in model.modules())
