class RunGuard:
    def __init__(self, max_steps, max_cost, max_calls_per_tool=None, repeat_limit=3, forbidden=()):
        self.max_steps = max_steps

    def check(self, tool, args, cost):
        return None          # allows everything

    def report(self):
        raise NotImplementedError
