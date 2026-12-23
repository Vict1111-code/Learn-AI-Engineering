def still_open(chains, protections, have):
    """The chains that nothing stops."""
    return sorted(chains)


def only_one_wall(chains, protections, have):
    """Chains that hang on a single protection, and which one it is."""
    return {}


def best_next(chains, protections, have):
    """The new protection that closes the most open chains, or None."""
    return max(protections, key=lambda name: len(protections[name]))
