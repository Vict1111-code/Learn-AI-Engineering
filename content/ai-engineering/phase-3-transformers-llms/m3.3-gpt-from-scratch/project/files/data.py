"""WikiText-2: English Wikipedia articles in three separate parts (CC BY-SA). Do not edit.

    from data import load
    train, valid, test = load()          # three strings: 10,780,437, 1,120,192 and 1,255,018 characters

The first call downloads about 13 MB into ./data and checks the files.
Rare words were replaced by <unk> and there are spaces around punctuation. That is how the makers published it.
"""
import hashlib
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/pytorch/examples/main/word_language_model/data/wikitext-2/"
PARTS = {
    "train": "9e9fa1ad55b1c2c95b08e37dd8e653f638fac2c6de904b79e813611eefbc985f",
    "valid": "f0737ed31fc1329026e95cb8b98e19c2a182c39c240ab909dc31abf2f8af58e8",
    "test": "d790b833ef8cf03a90db7bf1271b7520b83c45ce07ba3c1a9699df81e239eca0",
}


def load(folder="data"):
    texts = []
    for name, sha in PARTS.items():
        path = Path(folder) / f"wikitext-2-{name}.txt"
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            print("downloading", BASE + name + ".txt")
            urllib.request.urlretrieve(BASE + name + ".txt", path)
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != sha:
            raise RuntimeError(f"{path} is damaged or has changed: delete it and try again")
        texts.append(raw.decode("utf-8"))
    return tuple(texts)


if __name__ == "__main__":
    for name, text in zip(PARTS, load()):
        print(f"{name:<6} {len(text):>11,} characters")
