from fractions import Fraction


def rates_at(scores, labels, threshold):
    """(tpr, tnr) when the judge passes every score >= threshold."""
    raise NotImplementedError


def auc(scores, labels):
    """The chance that a human pass scores higher than a human fail, ties half."""
    raise NotImplementedError


def best_threshold(scores, labels, candidates=range(1, 11)):
    """The candidate with the highest (tpr + tnr) / 2; the first one on ties."""
    raise NotImplementedError


def evaluate(dev, test, candidates=range(1, 11)):
    """Choose the threshold on dev, report it on test."""
    raise NotImplementedError
