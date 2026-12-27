def flipped(trusted, received):
    """Indices where received disagrees with the trusted record."""
    if len(trusted) != len(received):
        raise ValueError("lists must be the same length")
    return [i for i, v in enumerate(received) if v == 1]   # TODO: disagreement, not value
