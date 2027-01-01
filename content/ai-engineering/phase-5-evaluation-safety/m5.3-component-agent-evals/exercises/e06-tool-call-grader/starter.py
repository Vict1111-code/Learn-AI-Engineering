def valid_args(call, schema):
    """The sorted list of problems with the call's tool and arguments; [] if it is valid."""
    return []


def grade_step(expected, actual, schema, loose=()):
    """One of: correct, abstained correctly, should have abstained, missed call, wrong tool, invalid args, wrong args."""
    raise NotImplementedError


def summary(grades):
    """Counts of each grade, plus "accuracy"."""
    raise NotImplementedError
