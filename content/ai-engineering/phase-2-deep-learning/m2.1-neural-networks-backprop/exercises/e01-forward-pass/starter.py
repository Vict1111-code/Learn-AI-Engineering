import numpy as np


def activate(z, name):
    raise NotImplementedError


def forward(X, layers, hidden="relu", output="linear"):
    raise NotImplementedError


def count_parameters(layers):
    raise NotImplementedError


def init_layers(sizes, seed=0):
    raise NotImplementedError
