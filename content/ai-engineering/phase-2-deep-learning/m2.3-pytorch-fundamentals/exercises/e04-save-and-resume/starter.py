import os

import torch


def save_checkpoint(path, model, optimizer, epoch):
    raise NotImplementedError


def load_checkpoint(path, model, optimizer=None):
    raise NotImplementedError


def freeze(model, prefix):
    raise NotImplementedError
