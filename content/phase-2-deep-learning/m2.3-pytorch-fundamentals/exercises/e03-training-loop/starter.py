import torch


def train_one_epoch(model, loader, loss_fn, optimizer, clip=None):
    raise NotImplementedError


def evaluate(model, loader, loss_fn):
    raise NotImplementedError


def fit(model, train_loader, val_loader, loss_fn, optimizer, epochs, patience=None):
    raise NotImplementedError
