def static_batching(lengths, slots):
    """Finish step of each request when a batch waits for its longest request."""
    raise NotImplementedError


def continuous_batching(lengths, slots):
    """Finish step of each request when a free slot takes the next request at once."""
    raise NotImplementedError


def summary(lengths, finish, slots):
    raise NotImplementedError
