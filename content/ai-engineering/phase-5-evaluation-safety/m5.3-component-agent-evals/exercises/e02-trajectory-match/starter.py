def same_call(e, a, ignore=()):
    raise NotImplementedError


def exact_match(expected, actual, ignore=()):
    raise NotImplementedError


def in_order_match(expected, actual, ignore=()):
    raise NotImplementedError


def any_order_match(expected, actual, ignore=()):
    raise NotImplementedError


def tool_scores(expected, actual):
    raise NotImplementedError


def forbidden_calls(actual, forbidden):
    raise NotImplementedError
