def fit(rows, numeric, categorical):
    raise NotImplementedError


def transform(row, stats):
    raise NotImplementedError


def save(stats):
    raise NotImplementedError


def load(text):
    raise NotImplementedError


def skew(stats, rows):
    raise NotImplementedError
