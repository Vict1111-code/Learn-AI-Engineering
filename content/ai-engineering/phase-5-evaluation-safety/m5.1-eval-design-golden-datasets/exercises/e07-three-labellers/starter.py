def count_table(labels, categories):
    """One row per item: how many labellers chose each category."""
    raise NotImplementedError


def fleiss_kappa(labels, categories):
    """Agreement of several labellers beyond chance, rounded to 4 places."""
    return 0.0


def majority(labels):
    """Per item, the label more than half the labellers chose, or None."""
    raise NotImplementedError


def no_majority(ids, labels):
    """The ids of items with no majority label."""
    raise NotImplementedError
