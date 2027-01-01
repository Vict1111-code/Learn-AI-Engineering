def longer_wins(pairs, who="judge"):
    """Share of decided pairs (lengths differ, no tie) where `who` picked the longer answer."""
    raise NotImplementedError


def bias_gap(pairs):
    """longer_wins for the judge minus longer_wins for the human."""
    raise NotImplementedError


def flips_to_longer(pairs):
    """Ids where the judge picked the longer answer and the human did not."""
    raise NotImplementedError


def length_penalty_verdict(pair, max_ratio=1.5):
    """The judge's verdict, or "tie" when it picked an answer much longer than the other."""
    raise NotImplementedError
