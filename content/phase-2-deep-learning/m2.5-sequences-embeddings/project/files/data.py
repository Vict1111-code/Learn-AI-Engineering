"""WikiText-2: about two million words of English Wikipedia articles (CC BY-SA), and a small test of neighbours. Do not edit.

    from data import GROUPS, load, neighbour_score
    text = load()                                   # downloads about 11 MB into ./data the first time
    mean, per_group = neighbour_score(vectors)      # vectors: {word: 1-D NumPy array}
"""
import hashlib
import urllib.request
from pathlib import Path

import numpy as np

URL = "https://raw.githubusercontent.com/pytorch/examples/main/word_language_model/data/wikitext-2/train.txt"
SHA256 = "9e9fa1ad55b1c2c95b08e37dd8e653f638fac2c6de904b79e813611eefbc985f"
GROUPS = {
    "numbers": "two three four five six seven eight nine ten",
    "months": "january february march april june july august september october november december",
    "countries": "england france germany spain italy russia china japan canada australia",
    "family": "father mother son daughter brother sister wife husband",
    "sports": "football baseball basketball cricket",
    "colours": "red blue green black white yellow",
    "music": "album song guitar vocals band lyrics",
    "military": "army battalion infantry regiment division brigade",
}


def load(folder="data"):
    path = Path(folder) / "wikitext-2-train.txt"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print("downloading", URL)
        urllib.request.urlretrieve(URL, path)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise RuntimeError(f"{path} is damaged or has changed: delete it and try again")
    return raw.decode("utf-8")


def neighbour_score(vectors):
    """For each word of a group: which share of its 5 nearest words (cosine) belongs to the same group?

    For groups with fewer than 6 words the best possible result still counts as 1. Words without a vector are left out.
    """
    words = sorted(vectors)
    E = np.stack([vectors[w] for w in words]).astype("float64")
    E /= np.maximum(np.linalg.norm(E, axis=1, keepdims=True), 1e-12)
    index, per_group = {w: i for i, w in enumerate(words)}, {}
    for name, members in GROUPS.items():
        group = [w for w in members.split() if w in index]
        if len(group) < 2:
            continue
        shares = []
        for w in group:
            similarity = E @ E[index[w]]
            similarity[index[w]] = -np.inf
            top = {words[i] for i in np.argsort(-similarity)[:5]}
            shares.append(len(top & set(group)) / min(5, len(group) - 1))
        per_group[name] = float(np.mean(shares))
    return float(np.mean(list(per_group.values()))), per_group


if __name__ == "__main__":
    text = load()
    print(len(text.split()), "tokens. It begins:", " ".join(text.split()[:20]))
