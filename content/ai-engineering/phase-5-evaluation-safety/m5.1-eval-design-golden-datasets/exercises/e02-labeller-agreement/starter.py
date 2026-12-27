def observed_agreement(a, b):
    raise NotImplementedError


def cohen_kappa(a, b):
    raise NotImplementedError


def confusions(a, b):
    raise NotImplementedError


def to_discuss(ids, a, b, order=("correct", "partial", "wrong")):
    raise NotImplementedError


def verdict(kappa):
    raise NotImplementedError
