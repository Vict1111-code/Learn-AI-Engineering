"""A synthetic company for the agent project: a week of support tickets, orders and deliveries, with one hidden cause
for the rise in complaints. Everything is made up and seeded, so runs can be repeated.

    from complaint_world import World
    w = World(scenario="late_lagos", seed=3)
    w.search_tickets(week="2026-W51", limit=20, offset=0)
    w.count_tickets(week="2026-W51", by="category")          # category, region or product
    w.delivery_stats(week="2026-W51", region="lagos")
    w.product_returns(week="2026-W51", product="P-17")
    w.payment_failures(week="2026-W51")
    w.send_report(to="manager", text="...", key="report-1")  # a side effect: needs approval in your agent
    w.truth()                                                # for your evaluator only: never give it to the agent

Scenarios: "late_lagos", "late_kano", "bad_batch", "payment_outage", "normal_week", "two_causes".
Each tool call is counted in w.calls, and w.fail_rate makes tools fail at random (TimeoutError) to test recovery.
"""
import random

REGIONS = ["lagos", "abuja", "kano", "port-harcourt", "enugu"]
PRODUCTS = [f"P-{i}" for i in range(10, 30)]
CATEGORIES = ["late", "damaged", "wrong_item", "payment", "other"]


class World:
    def __init__(self, scenario="late_lagos", seed=3, fail_rate=0.0):
        self.scenario, self.rng, self.fail_rate = scenario, random.Random(seed), fail_rate
        self.calls, self.reports = [], {}
        rng = self.rng
        self.week = "2026-W51"
        self.tickets = []
        base = 60
        for i in range(base):
            self.tickets.append(self._ticket(i, rng.choice(CATEGORIES[:3] + ["other"]), rng.choice(REGIONS), rng.choice(PRODUCTS)))
        extra = []
        if scenario in ("late_lagos", "two_causes"):
            extra += [("late", "lagos", rng.choice(PRODUCTS)) for _ in range(45)]
        if scenario == "late_kano":
            extra += [("late", "kano", rng.choice(PRODUCTS)) for _ in range(40)]
        if scenario in ("bad_batch", "two_causes"):
            extra += [("damaged", rng.choice(REGIONS), "P-17") for _ in range(35)]
        if scenario == "payment_outage":
            extra += [("payment", rng.choice(REGIONS), rng.choice(PRODUCTS)) for _ in range(50)]
        for j, (cat, reg, prod) in enumerate(extra):
            self.tickets.append(self._ticket(base + j, cat, reg, prod))
        rng.shuffle(self.tickets)

    def _ticket(self, i, category, region, product):
        texts = {"late": "My order has not arrived yet.", "damaged": "The item arrived broken.",
                 "wrong_item": "I received the wrong item.", "payment": "I was charged but the order failed.",
                 "other": "I have a question about my account."}
        return {"id": f"TK-{1000 + i}", "category": category, "region": region, "product": product, "text": texts[category]}

    def _call(self, name):
        self.calls.append(name)
        if self.fail_rate and self.rng.random() < self.fail_rate:
            raise TimeoutError(f"{name} did not answer in 3 s")

    def search_tickets(self, week, limit=20, offset=0):
        self._call("search_tickets")
        rows = self.tickets[offset:offset + min(limit, 50)]
        return {"week": week, "total": len(self.tickets), "offset": offset, "tickets": rows}

    def count_tickets(self, week, by="category"):
        self._call("count_tickets")
        if by not in ("category", "region", "product"):
            raise ValueError("by must be category, region or product")
        counts = {}
        for t in self.tickets:
            counts[t[by]] = counts.get(t[by], 0) + 1
        return {"week": week, "by": by, "counts": dict(sorted(counts.items(), key=lambda kv: -kv[1]))}

    def delivery_stats(self, week, region):
        self._call("delivery_stats")
        if region not in REGIONS:
            raise ValueError(f"unknown region {region}; regions are {', '.join(REGIONS)}")
        late = 0.09
        if (self.scenario in ("late_lagos", "two_causes") and region == "lagos") or (self.scenario == "late_kano" and region == "kano"):
            late = 0.31
        return {"week": week, "region": region, "late_share": late, "usual_late_share": 0.09}

    def product_returns(self, week, product):
        self._call("product_returns")
        rate = 0.21 if self.scenario in ("bad_batch", "two_causes") and product == "P-17" else 0.03
        return {"week": week, "product": product, "return_rate": rate, "usual_return_rate": 0.03}

    def payment_failures(self, week):
        self._call("payment_failures")
        share = 0.12 if self.scenario == "payment_outage" else 0.01
        return {"week": week, "failed_share": share, "usual_failed_share": 0.01}

    def send_report(self, to, text, key):
        self._call("send_report")
        if key in self.reports:
            return {"report_id": self.reports[key]["report_id"], "duplicate": True}
        self.reports[key] = {"report_id": f"RP-{len(self.reports) + 1}", "to": to, "text": text}
        return {"report_id": self.reports[key]["report_id"], "duplicate": False}

    def truth(self):
        return {"late_lagos": [("late", "lagos")], "late_kano": [("late", "kano")], "bad_batch": [("damaged", "P-17")],
                "payment_outage": [("payment", None)], "normal_week": [], "two_causes": [("late", "lagos"), ("damaged", "P-17")]}[self.scenario]
