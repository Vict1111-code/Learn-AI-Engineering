"""Tiny Shakespeare: about 1.1 million characters from the plays, with a fixed split. Do not edit.

    from data import CHARS, decode, encode, load
    train, val, test = load()          # 1-D int64 tensors: the first 90%, the next 5%, the last 5% of the text
"""
import hashlib
import urllib.request
from pathlib import Path

import torch

URL = "https://raw.githubusercontent.com/karpathy/char-rnn/master/data/tinyshakespeare/input.txt"
SHA256 = "86c4e6aa9db7c042ec79f339dcb96d42b0075e16b8fc2e86bf0ca57e2dc565ed"
CHARS = "\n !$&',-.3:;?ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
_NUMBER = {c: i for i, c in enumerate(CHARS)}


def encode(text):
    return torch.tensor([_NUMBER[c] for c in text], dtype=torch.int64)


def decode(ids):
    return "".join(CHARS[int(i)] for i in ids)


def load(folder="data"):
    path = Path(folder) / "tinyshakespeare.txt"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print("downloading", URL)
        urllib.request.urlretrieve(URL, path)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise RuntimeError(f"{path} is damaged or has changed: delete it and try again")
    ids = encode(raw.decode("ascii"))
    a, b = int(0.9 * len(ids)), int(0.95 * len(ids))
    return ids[:a], ids[a:b], ids[b:]


if __name__ == "__main__":
    print([len(part) for part in load()], len(CHARS), "different characters")
