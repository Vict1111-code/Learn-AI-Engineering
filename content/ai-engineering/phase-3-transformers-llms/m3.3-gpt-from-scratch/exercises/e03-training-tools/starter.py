import math

import torch
from torch import nn


def learning_rate(step, steps, top, warmup, low=0.1):
    raise NotImplementedError


def parameter_groups(model, decay):
    raise NotImplementedError


def accumulated_step(model, optimizer, batches, clip=1.0):
    raise NotImplementedError


def evaluate(model, x, y, batch=32):
    raise NotImplementedError


def memorize(model, x, y, steps=200, lr=3e-3):
    raise NotImplementedError
