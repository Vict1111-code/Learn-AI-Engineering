def rate(group):
    raise NotImplementedError


def z_score(base, canary):
    raise NotImplementedError


def verdict(base, canary, max_increase=0.01, z_needed=2.0, min_requests=500):
    return "promote"


def requests_needed(base_rate, increase, z=2.0):
    raise NotImplementedError
