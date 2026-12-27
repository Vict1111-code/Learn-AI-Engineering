def to_system(verdict, shown_first, shown_second):
    raise NotImplementedError


def final_verdict(record):
    raise NotImplementedError


def consistency(records):
    raise NotImplementedError


def win_rate(records, system):
    raise NotImplementedError


def first_position_rate(records):
    raise NotImplementedError


def naive_win_rate(records, system):
    raise NotImplementedError
