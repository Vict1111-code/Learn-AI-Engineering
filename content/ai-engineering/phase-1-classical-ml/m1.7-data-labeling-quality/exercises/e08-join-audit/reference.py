from collections import Counter


def join_audit(left, right, key):
    lcount = Counter(r[key] for r in left)
    rcount = Counter(r[key] for r in right)
    inner = sum(rcount[r[key]] for r in left)
    return {
        "left_rows": len(left),
        "right_rows": len(right),
        "matched_keys": len(set(lcount) & set(rcount)),
        "left_only": sorted(set(lcount) - set(rcount), key=str),
        "right_only": sorted(set(rcount) - set(lcount), key=str),
        "duplicate_right_keys": sorted((k for k, n in rcount.items() if n > 1), key=str),
        "rows_after_inner": inner,
        "rows_after_left": inner + sum(1 for r in left if rcount[r[key]] == 0),
    }


def safe_left_join(left, right, key, suffixes=("_left", "_right")):
    rcount = Counter(r[key] for r in right)
    dup = sorted((k for k, n in rcount.items() if n > 1), key=str)
    if dup:
        raise ValueError(f"right side has duplicate keys: {dup}")
    by_key = {r[key]: r for r in right}
    lcols = [c for r in left for c in r]
    rcols = [c for r in right for c in r if c != key]
    lset, rset = set(lcols), set(rcols)
    rcols = list(dict.fromkeys(rcols))
    out = []
    for row in left:
        merged = {}
        for c, v in row.items():
            merged[c + suffixes[0] if c != key and c in rset else c] = v
        match = by_key.get(row[key])
        for c in rcols:
            merged[c + suffixes[1] if c in lset else c] = None if match is None else match.get(c)
        out.append(merged)
    return out
