def join_audit(left, right, key):
    raise NotImplementedError


def safe_left_join(left, right, key, suffixes=("_left", "_right")):
    out = []                                   # placeholder: a plain join that multiplies rows silently
    for row in left:
        for other in right:
            if other[key] == row[key]:
                out.append({**row, **other})
    return out
