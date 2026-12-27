def flipped(trusted, received):
    """Indices where received disagrees with the trusted record."""
    if len(trusted) != len(received):
        raise ValueError("lists must be the same length")
    return [i for i, (t, r) in enumerate(zip(trusted, received)) if t != r]
