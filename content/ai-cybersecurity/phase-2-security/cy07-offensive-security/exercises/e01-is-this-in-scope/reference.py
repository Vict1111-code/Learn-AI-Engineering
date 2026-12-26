def in_scope(target, scope, day, start, end):
    """Return True only if the target is allowed and the day is within the range."""
    return target in scope and start <= day <= end
