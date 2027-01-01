STAGES = ("route", "retrieve", "generate", "check")


def first_failure(record, stages=STAGES):
    """The first stage whose check failed, or None."""
    raise NotImplementedError


def attribute(records, stages=STAGES):
    """How many cases each stage was the first to fail, plus "passed"."""
    raise NotImplementedError


def blame_share(records, stages=STAGES):
    """Each stage's share of the failed cases, rounded to 4 places."""
    raise NotImplementedError


def masked(records, stages=STAGES):
    """(id, first failing stage, later failing stages) for cases where more than one stage failed."""
    return []
