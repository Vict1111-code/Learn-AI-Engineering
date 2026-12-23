import torch
from torch import nn
from torch.utils.checkpoint import checkpoint


def saved_bytes(fn, exclude=()):
    sizes, alive = {}, []
    known = {t.untyped_storage().data_ptr() for t in exclude}

    def pack(t):
        storage = t.untyped_storage()
        if storage.data_ptr() not in known:
            sizes[storage.data_ptr()] = storage.nbytes()
        alive.append(t)
        return t
    with torch.autograd.graph.saved_tensors_hooks(pack, lambda t: t):
        result = fn()                               # the result keeps the graph alive as well
    del result
    return sum(sizes.values())


class CheckpointedStack(nn.Module):
    def __init__(self, blocks, every):
        super().__init__()
        self.blocks, self.every = nn.ModuleList(blocks), every

    def _segment(self, start, stop):
        def run(x):
            for block in self.blocks[start:stop]:
                x = block(x)
            return x
        return run

    def forward(self, x):
        n = len(self.blocks)
        if not self.every or not self.training:
            return self._segment(0, n)(x)
        for start in range(0, n, self.every):
            x = checkpoint(self._segment(start, start + self.every), x, use_reentrant=False)
        return x


def best_segment(n):
    return min(range(1, n + 1), key=lambda k: (-(-n // k) + k, k))
