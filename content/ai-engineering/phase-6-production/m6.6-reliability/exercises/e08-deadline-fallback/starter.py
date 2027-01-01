def timeouts(deadline, chain, margin=0.1):
    return [(name, limit) for name, limit in chain]


def attempt(fn, timeout):
    return fn(timeout)


def answer(deadline, providers, margin=0.1):
    raise NotImplementedError
