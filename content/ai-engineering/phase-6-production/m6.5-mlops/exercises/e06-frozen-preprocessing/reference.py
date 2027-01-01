import json
import math


def _present(rows, col):
    return [r.get(col) for r in rows if r.get(col) is not None]


def fit(rows, numeric, categorical):
    out = {"numeric": {}, "categorical": {}}
    for col in numeric:
        values = _present(rows, col)
        mean = sum(values) / len(values)
        std = math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))
        out["numeric"][col] = {"mean": mean, "std": std or 1.0}
    for col in categorical:
        out["categorical"][col] = sorted({str(v) for v in _present(rows, col)})
    return out


def transform(row, stats):
    vec = []
    for col in sorted(stats["numeric"]):
        s = stats["numeric"][col]
        value = row.get(col)
        value = s["mean"] if value is None else value
        vec.append(round((value - s["mean"]) / s["std"], 6))
    for col in sorted(stats["categorical"]):
        cats = stats["categorical"][col]
        value = row.get(col)
        value = None if value is None else str(value)
        vec.extend(1.0 if value == c else 0.0 for c in cats)
    return vec


def save(stats):
    return json.dumps(stats, sort_keys=True)


def load(text):
    return json.loads(text)


def skew(stats, rows):
    out = {}
    for col, s in stats["numeric"].items():
        values = _present(rows, col)
        out[col] = round(abs(sum(values) / len(values) - s["mean"]) / s["std"], 3) if values else None
    out["unseen"] = {}
    for col, cats in stats["categorical"].items():
        known = set(cats)
        unseen = sum(1 for r in rows if r.get(col) is None or str(r.get(col)) not in known)
        out["unseen"][col] = round(unseen / len(rows), 3) if rows else 0.0
    return out
