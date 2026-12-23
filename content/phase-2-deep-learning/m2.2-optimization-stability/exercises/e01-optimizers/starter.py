import numpy as np


class SGD:
    def __init__(self, lr, momentum=0.0):
        raise NotImplementedError

    def step(self, params, grads):
        raise NotImplementedError


class Adam:
    def __init__(self, lr, betas=(0.9, 0.999), eps=1e-8):
        raise NotImplementedError

    def step(self, params, grads):
        raise NotImplementedError


class AdamW(Adam):
    def __init__(self, lr, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.01):
        raise NotImplementedError

    def step(self, params, grads):
        raise NotImplementedError
