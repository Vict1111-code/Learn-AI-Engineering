import numpy as np


class SGD:
    def __init__(self, lr, momentum=0.0):
        self.lr, self.momentum, self.v = lr, momentum, {}

    def step(self, params, grads):
        for k, p in params.items():
            self.v[k] = self.momentum * self.v.get(k, 0.0) + grads[k]
            p -= self.lr * self.v[k]


class Adam:
    def __init__(self, lr, betas=(0.9, 0.999), eps=1e-8):
        self.lr, self.betas, self.eps = lr, betas, eps
        self.m, self.s, self.t = {}, {}, 0

    def step(self, params, grads):
        self.t += 1
        b1, b2 = self.betas
        for k, p in params.items():
            g = grads[k]
            self.m[k] = b1 * self.m.get(k, 0.0) + (1 - b1) * g
            self.s[k] = b2 * self.s.get(k, 0.0) + (1 - b2) * g ** 2
            m_hat = self.m[k] / (1 - b1 ** self.t)
            s_hat = self.s[k] / (1 - b2 ** self.t)
            p -= self.lr * m_hat / (np.sqrt(s_hat) + self.eps)


class AdamW(Adam):
    def __init__(self, lr, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.01):
        super().__init__(lr, betas, eps)
        self.weight_decay = weight_decay

    def step(self, params, grads):
        for p in params.values():
            p -= self.lr * self.weight_decay * p
        super().step(params, grads)
