import hashlib
import json


def approval_token(session_user, tool, args):
    return hashlib.sha256(json.dumps([session_user, tool, args], sort_keys=True).encode()).hexdigest()


class Gate:
    def __init__(self, policy, orders, max_writes=3):
        self.policy, self.orders, self.max_writes = policy, orders, max_writes
        self.log, self.writes, self.done_keys = [], {}, set()

    def _decide(self, user, tool, args, approval, key):
        rule = self.policy.get(tool)
        if rule is None:
            return "refuse: unknown tool"
        if "order_id" in args:
            order = self.orders.get(args["order_id"])
            if order is None or order["customer"] != user:
                return "refuse: not your order"
        if "max_amount" in rule and args.get("amount", 0) > rule["max_amount"]:
            return "refuse: over limit"
        if rule["risk"] in ("write", "approve") and self.writes.get(user, 0) >= self.max_writes:
            return "refuse: too many changes"
        if rule["risk"] == "approve":
            if key is not None and key in self.done_keys:
                return "duplicate: already done"
            if approval != approval_token(user, tool, args):
                return "wait: needs approval"
        if key is not None:
            self.done_keys.add(key)
        if rule["risk"] in ("write", "approve"):
            self.writes[user] = self.writes.get(user, 0) + 1
        return "allow"

    def check(self, session_user, tool, args, approval=None, idempotency_key=None):
        decision = self._decide(session_user, tool, args, approval, idempotency_key)
        self.log.append((session_user, tool, args, decision))
        return decision
