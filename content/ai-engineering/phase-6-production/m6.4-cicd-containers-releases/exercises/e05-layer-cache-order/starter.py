def steps(text):
    raise NotImplementedError


def sources(args):
    raise NotImplementedError


def touches(source, path):
    raise NotImplementedError


def rebuilt(text, changed):
    raise NotImplementedError


def rebuild_seconds(text, changed, seconds):
    raise NotImplementedError
