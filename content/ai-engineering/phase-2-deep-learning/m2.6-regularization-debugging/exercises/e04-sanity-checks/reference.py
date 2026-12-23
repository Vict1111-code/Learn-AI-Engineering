import math

import torch
import torch.nn.functional as F


@torch.no_grad()
def first_loss(model, X, y, classes):
    return F.cross_entropy(model(X), y).item(), math.log(classes)


def can_memorize(make_model, X, y, steps=300, lr=0.01, target=0.05):
    model = make_model()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    for _ in range(steps):
        loss = F.cross_entropy(model(X), y)
        if loss.item() < target:
            return True
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    return False


def silent_parameters(model, X, y):
    model.zero_grad(set_to_none=True)
    F.cross_entropy(model(X), y).backward()
    silent = [n for n, p in model.named_parameters() if p.requires_grad and (p.grad is None or not p.grad.any())]
    model.zero_grad(set_to_none=True)
    return silent


def mixes_rows(model, X):
    X = X.detach().clone().requires_grad_(True)
    grad, = torch.autograd.grad(model(X)[0].sum(), X)
    return bool(grad[1:].any())


@torch.no_grad()
def first_bad_layer(model, X):
    bad, hooks = [], []

    def watch(name):
        def hook(module, inputs, output):
            if not torch.isfinite(output).all():
                bad.append(name)
        return hook
    try:
        for name, module in model.named_modules():
            if not list(module.children()):
                hooks.append(module.register_forward_hook(watch(name)))
        model(X)
    finally:
        for h in hooks:
            h.remove()
    return bad[0] if bad else None
