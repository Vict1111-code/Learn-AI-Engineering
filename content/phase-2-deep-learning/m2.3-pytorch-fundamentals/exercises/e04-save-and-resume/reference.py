import os

import torch


def save_checkpoint(path, model, optimizer, epoch):
    tmp = f"{path}.tmp"
    torch.save({"model": model.state_dict(), "optimizer": optimizer.state_dict(), "epoch": epoch, "rng": torch.get_rng_state()}, tmp)
    os.replace(tmp, path)


def load_checkpoint(path, model, optimizer=None):
    ck = torch.load(path, map_location="cpu", weights_only=True)
    model.load_state_dict(ck["model"])
    if optimizer is not None:
        optimizer.load_state_dict(ck["optimizer"])
        torch.set_rng_state(ck["rng"])
    return ck["epoch"]


def freeze(model, prefix):
    hit = False
    for name, p in model.named_parameters():
        if name.startswith(prefix):
            p.requires_grad_(False)
            hit = True
    if not hit:
        raise ValueError(f"no parameter starts with {prefix!r}")
    return sum(p.numel() for p in model.parameters() if p.requires_grad)
