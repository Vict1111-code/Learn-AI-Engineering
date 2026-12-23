import torch
from torch import nn


def replace_head(model, classes):
    raise NotImplementedError


def freeze_backbone(model):
    raise NotImplementedError


def training_mode(model):
    raise NotImplementedError


def parameter_groups(model, backbone_lr, head_lr):
    raise NotImplementedError


def extract_features(model, X, batch_size=256):
    raise NotImplementedError
