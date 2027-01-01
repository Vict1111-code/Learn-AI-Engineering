def kfold_indices(n, k):
    if k < 2 or k > n:
        raise ValueError("k must be between 2 and n")
    sizes = [n // k + (1 if i < n % k else 0) for i in range(k)]
    folds, start = [], 0
    for size in sizes:
        test = list(range(start, start + size))
        train = [i for i in range(n) if i < start or i >= start + size]
        folds.append((train, test))
        start += size
    return folds


def group_kfold(groups, k):
    families = {}
    for i, g in enumerate(groups):
        families.setdefault(g, []).append(i)
    if k < 2 or k > len(families):
        raise ValueError("k must be between 2 and the number of families")
    order = sorted(families, key=lambda g: (-len(families[g]), str(g)))
    fold_of, load = {}, [0] * k
    for g in order:
        f = min(range(k), key=lambda j: (load[j], j))
        fold_of[g] = f
        load[f] += len(families[g])
    folds = []
    for f in range(k):
        test = [i for i, g in enumerate(groups) if fold_of[g] == f]
        train = [i for i, g in enumerate(groups) if fold_of[g] != f]
        folds.append((train, test))
    return folds


def leaks(folds, groups):
    out = []
    for train, test in folds:
        shared = {groups[i] for i in train} & {groups[i] for i in test}
        out.append(sorted(shared, key=str))
    return out
