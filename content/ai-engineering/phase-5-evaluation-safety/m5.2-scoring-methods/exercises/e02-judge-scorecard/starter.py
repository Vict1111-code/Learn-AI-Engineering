def scorecard(human, judge):
    raise NotImplementedError


def disagreements(ids, human, judge):
    raise NotImplementedError


def corrected_rate(observed, tpr, tnr):
    raise NotImplementedError


def trustworthy(card, min_rate=0.8):
    raise NotImplementedError
