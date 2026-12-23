import numpy as np


def sequence_logprob(logits, tokens, mask):
    raise NotImplementedError


def log_sigmoid(x):
    raise NotImplementedError


def dpo_loss(policy_good, policy_bad, ref_good, ref_bad, beta):
    raise NotImplementedError


def dpo_gradient(policy_good, policy_bad, ref_good, ref_bad, beta):
    raise NotImplementedError


def train_table(pairs, answers, beta, steps=500, lr=1.0):
    raise NotImplementedError
