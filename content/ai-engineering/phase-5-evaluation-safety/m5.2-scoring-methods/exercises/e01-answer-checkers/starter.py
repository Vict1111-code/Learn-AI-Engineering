def normalise(text):
    raise NotImplementedError


def exact(output, reference):
    raise NotImplementedError


def token_f1(output, reference):
    raise NotImplementedError


def numbers(text):
    raise NotImplementedError


def numbers_match(output, reference, rel_tol=0.0):
    raise NotImplementedError


def failed_checks(answer, checks):
    raise NotImplementedError
