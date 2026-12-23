import numpy as np


def output_size(size, kernel, stride=1, padding=0):
    raise NotImplementedError


def conv2d(x, W, b, stride=1, padding=0):
    raise NotImplementedError


def max_pool2d(x, size):
    raise NotImplementedError


def receptive_field(layers):
    raise NotImplementedError
