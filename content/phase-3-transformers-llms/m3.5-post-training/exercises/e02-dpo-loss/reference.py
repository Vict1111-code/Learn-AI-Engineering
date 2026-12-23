import numpy as np


def _log_softmax(x):
    x = x - x.max(axis=-1, keepdims=True)
    return x - np.log(np.exp(x).sum(axis=-1, keepdims=True))


def sequence_logprob(logits, tokens, mask):
    logp = np.take_along_axis(_log_softmax(np.asarray(logits, float)), np.asarray(tokens)[..., None], axis=-1)[..., 0]
    return (logp * mask).sum(axis=-1)


def log_sigmoid(x):
    x = np.asarray(x, float)
    return np.minimum(x, 0) - np.log1p(np.exp(-np.abs(x)))


def dpo_loss(policy_good, policy_bad, ref_good, ref_bad, beta):
    good = beta * (np.asarray(policy_good) - ref_good)
    bad = beta * (np.asarray(policy_bad) - ref_bad)
    return float(-log_sigmoid(good - bad).mean()), good, bad


def dpo_gradient(policy_good, policy_bad, ref_good, ref_bad, beta):
    h = beta * ((np.asarray(policy_good) - ref_good) - (np.asarray(policy_bad) - ref_bad))
    weight = beta * np.exp(log_sigmoid(-h)) / h.size
    return -weight, weight


def train_table(pairs, answers, beta, steps=500, lr=1.0):
    prompts = max(p for p, _, _ in pairs) + 1
    table, ref = np.zeros((prompts, answers)), _log_softmax(np.zeros((prompts, answers)))
    p, g, b = (np.array(c) for c in zip(*pairs))
    eye = np.eye(answers)
    for _ in range(steps):
        logp = _log_softmax(table)
        d_good, d_bad = dpo_gradient(logp[p, g], logp[p, b], ref[p, g], ref[p, b], beta)
        probs = np.exp(logp[p])
        grad = np.zeros_like(table)
        np.add.at(grad, p, d_good[:, None] * (eye[g] - probs) + d_bad[:, None] * (eye[b] - probs))
        table -= lr * grad
    return table
