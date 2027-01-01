import numpy as np


def error_share_by_slice(y, pred, groups):
    y, pred, groups = np.asarray(y), np.asarray(pred), np.asarray(groups)
    wrong = y != pred
    total_rows, total_err = len(y), int(wrong.sum())
    out = {}
    for g in sorted(set(groups.tolist())):
        m = groups == g
        errors = int(np.sum(wrong & m))
        out[g] = {"n": int(m.sum()), "errors": errors,
                  "row_share": float(m.sum() / total_rows),
                  "error_share": float(errors / total_err) if total_err else 0.0}
    return out


def over_represented(report, ratio=1.5, min_n=1):
    hits = [(g, v["error_share"] / v["row_share"]) for g, v in report.items()
            if v["n"] >= min_n and v["errors"] > 0 and v["error_share"] >= ratio * v["row_share"]]
    return [g for g, _ in sorted(hits, key=lambda h: -h[1])]


def most_confident_errors(y, p, k, threshold=0.5):
    y, p = np.asarray(y), np.asarray(p, dtype=float)
    said = (p >= threshold).astype(int)
    conf = np.where(said == 1, p, 1 - p)
    wrong = np.where(said != y)[0]
    order = sorted(wrong.tolist(), key=lambda i: (-conf[i], i))
    return order[:k]
