import json


class RunGuard:
    def __init__(self, max_steps, max_cost, max_calls_per_tool=None, repeat_limit=3, forbidden=()):
        self.max_steps = max_steps
        self.max_cost = max_cost
        self.max_calls = dict(max_calls_per_tool or {})
        self.repeat_limit = repeat_limit
        self.forbidden = set(forbidden)
        self.steps, self.spent, self.calls, self.stopped = 0, 0.0, {}, None
        self.recent = []

    def _reason(self, tool, args, cost):
        if self.stopped:
            return self.stopped
        if tool in self.forbidden:
            return f"forbidden: {tool}"
        if self.steps + 1 > self.max_steps:
            return "step_limit"
        if round(self.spent + cost, 6) > self.max_cost:
            return "cost_limit"
        if tool in self.max_calls and self.calls.get(tool, 0) >= self.max_calls[tool]:
            return f"tool_limit: {tool}"
        key = (tool, json.dumps(args, sort_keys=True))
        need = self.repeat_limit - 1
        if need >= 0 and len(self.recent) >= need and all(k == key for k in self.recent[len(self.recent) - need:]):
            return f"repeating: {tool}"
        return None

    def check(self, tool, args, cost):
        reason = self._reason(tool, args, cost)
        if reason:
            self.stopped = reason
            return reason
        self.steps += 1
        self.spent += cost
        self.calls[tool] = self.calls.get(tool, 0) + 1
        self.recent.append((tool, json.dumps(args, sort_keys=True)))
        return None

    def report(self):
        return {"steps": self.steps, "spent": round(self.spent, 6), "calls": dict(self.calls), "stopped": self.stopped}
