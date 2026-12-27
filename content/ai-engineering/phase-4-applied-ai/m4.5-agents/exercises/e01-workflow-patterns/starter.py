class GateFailed(Exception):
    pass


def chain(steps, gates, value):
    raise NotImplementedError


def route(message, classify, handlers, default):
    raise NotImplementedError


def vote(checks, value, quorum):
    raise NotImplementedError


def refine(draft, improve, judge, max_rounds):
    raise NotImplementedError
