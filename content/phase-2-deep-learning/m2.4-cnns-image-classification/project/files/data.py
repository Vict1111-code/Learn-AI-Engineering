"""Fashion-MNIST: 70,000 real product photos, 28x28 grey pixels, 10 classes (Zalando, MIT license). Do not edit.

    from data import CLASSES, load, small_task
    train, val, test = load()              # (images, labels): 55,000 / 5,000 / 10,000. images (N, 1, 28, 28), values 0 to 1
    old, few, new_test = small_task()      # Part C: a big set of 5 classes, and 20 images each of 5 other classes

The first call downloads about 30 MB from the official repository into ./data and checks the files.
"""
import gzip
import hashlib
import urllib.request
from pathlib import Path

import numpy as np
import torch

URL = "https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/"
FILES = {
    "train-images-idx3-ubyte.gz": "3aede38d61863908ad78613f6a32ed271626dd12800ba2636569512369268a84",
    "train-labels-idx1-ubyte.gz": "a04f17134ac03560a47e3764e11b92fc97de4d1bfaf8ba1a3aa29af54cc90845",
    "t10k-images-idx3-ubyte.gz": "346e55b948d973a97e58d2351dde16a484bd415d4595297633bb08f03db6a073",
    "t10k-labels-idx1-ubyte.gz": "67da17c76eaffca5446c3361aaab5c3cd6d1c2608764d35dfb1850b086bf8dd5",
}
CLASSES = ["T-shirt", "Trouser", "Pullover", "Dress", "Coat", "Sandal", "Shirt", "Sneaker", "Bag", "Ankle boot"]
OLD, NEW = [0, 1, 5, 7, 8], [2, 3, 4, 6, 9]


def _read(name, folder):
    path = Path(folder) / name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print("downloading", name)
        urllib.request.urlretrieve(URL + name, path)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != FILES[name]:
        raise RuntimeError(f"{path} is damaged: delete it and run again")
    data = gzip.decompress(raw)
    if "images" in name:
        return torch.from_numpy(np.frombuffer(data, np.uint8, offset=16).reshape(-1, 1, 28, 28).copy()).float() / 255
    return torch.from_numpy(np.frombuffer(data, np.uint8, offset=8).astype("int64"))


def load(folder="data"):
    X, y, X_test, y_test = (_read(name, folder) for name in FILES)
    order = torch.randperm(len(y), generator=torch.Generator().manual_seed(0))
    a, b = order[:55_000], order[55_000:]
    return (X[a], y[a]), (X[b], y[b]), (X_test, y_test)


def small_task(folder="data", per_class=20):
    """Classes are renumbered 0 to 4 in both tasks. The 100 new images and their test set never appear in the old one."""
    (X, y), _, (X_test, y_test) = load(folder)
    pick = lambda labels, wanted: torch.isin(labels, torch.tensor(wanted))
    renumber = lambda labels, wanted: torch.tensor([wanted.index(int(v)) for v in labels])
    old = (X[pick(y, OLD)], renumber(y[pick(y, OLD)], OLD))
    rows = torch.cat([torch.where(y == c)[0][:per_class] for c in NEW])
    keep = pick(y_test, NEW)
    return old, (X[rows], renumber(y[rows], NEW)), (X_test[keep], renumber(y_test[keep], NEW))


if __name__ == "__main__":
    for name, (X, y) in zip(("train", "val", "test"), load()):
        print(name, tuple(X.shape), "class counts:", torch.bincount(y).tolist())
