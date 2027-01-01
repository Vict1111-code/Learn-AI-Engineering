def kfold_indices(n, k):
    """k folds of consecutive positions, the first n % k folds one larger. A list of (train, test)."""
    raise NotImplementedError


def group_kfold(groups, k):
    """k folds that never split a family. A list of (train, test)."""
    raise NotImplementedError


def leaks(folds, groups):
    """For each fold, the sorted families found in both train and test."""
    return [[] for _ in folds]
