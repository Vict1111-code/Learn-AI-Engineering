import torch
import torch.nn.functional as F


def bug01_linear(x, W, b):
    """x (B, D), W (D, K), b (K,) -> (B, K)."""
    return x @ W + b


def bug02_mse(pred, y):
    """pred (B, 1) from a model, y (B,) from the data -> mean squared error, one number."""
    return ((pred.squeeze(1) - y) ** 2).mean()


def bug03_flatten(images):
    """images (B, C, H, W) -> (B, C*H*W), one row per image."""
    return images.flatten(start_dim=1)


def bug04_channels_first(images):
    """images (B, H, W, C) as loaded from files -> (B, C, H, W) as PyTorch wants them."""
    return images.permute(0, 3, 1, 2)


def bug05_unit_rows(x):
    """x (B, D) -> (B, D), every row divided by its own length."""
    return x / x.norm(dim=1, keepdim=True)


def bug06_normalize_channels(images, mean, std):
    """images (B, C, H, W), mean (C,), std (C,) -> same shape, normalized per channel."""
    return (images - mean[:, None, None]) / std[:, None, None]


def bug07_sequence_loss(logits, targets):
    """logits (B, T, V), targets (B, T) with token numbers -> mean cross-entropy over all B*T tokens."""
    return F.cross_entropy(logits.flatten(0, 1), targets.flatten())


def bug08_probabilities(logits):
    """logits (B, V) -> (B, V), where every row adds up to 1."""
    return logits.softmax(dim=1)


def bug09_mean_without_padding(x, mask):
    """x (B, T, D), mask (B, T) True for real steps -> (B, D), the mean over the real steps only."""
    m = mask.unsqueeze(-1).to(x.dtype)
    return (x * m).sum(dim=1) / m.sum(dim=1).clamp(min=1)


def bug10_pair_scores(a, b):
    """a (B, D), b (B, D) -> (B,), the dot product of row i of a with row i of b."""
    return (a * b).sum(dim=1)
