def normalize_usage(provider, usage):
    raise NotImplementedError


def cost(usage, prices):
    raise NotImplementedError


class Ledger:
    def add(self, label, provider, usage):
        raise NotImplementedError

    def totals(self):
        raise NotImplementedError

    def cache_hit_rate(self):
        raise NotImplementedError

    def by_label(self, prices):
        raise NotImplementedError
