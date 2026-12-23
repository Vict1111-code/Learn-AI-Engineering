import torch
import torch.nn.functional as F


def first_loss(model, X, y, classes):
    raise NotImplementedError


def can_memorize(make_model, X, y, steps=300, lr=0.01, target=0.05):
    raise NotImplementedError


def silent_parameters(model, X, y):
    raise NotImplementedError


def mixes_rows(model, X):
    raise NotImplementedError


def first_bad_layer(model, X):
    raise NotImplementedError
