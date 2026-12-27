def diff(before, after):
    raise NotImplementedError


def touched(changes):
    raise NotImplementedError


def unexpected(changes, allowed):
    raise NotImplementedError


def expected_change_made(changes, record_id, field, new):
    raise NotImplementedError


def clashes(state):
    raise NotImplementedError
