def walls(steps, protections, have):
    """The protections that we have and that stop this chain."""
    return [name for name in have if not protections.get(name, set()).isdisjoint(steps)]


def still_open(chains, protections, have):
    """The chains that nothing stops."""
    return sorted(name for name, steps in chains.items() if not walls(steps, protections, set(have)))


def only_one_wall(chains, protections, have):
    """Chains that hang on a single protection, and which one it is."""
    found = {name: walls(steps, protections, set(have)) for name, steps in chains.items()}
    return {name: list_of_walls[0] for name, list_of_walls in found.items() if len(list_of_walls) == 1}


def best_next(chains, protections, have):
    """The new protection that closes the most open chains, or None."""
    open_chains = still_open(chains, protections, have)

    def closes(name):
        return sum(1 for chain in open_chains if not protections[name].isdisjoint(chains[chain]))

    candidates = sorted(name for name in protections if name not in have and closes(name))
    return max(candidates, key=closes) if candidates else None
