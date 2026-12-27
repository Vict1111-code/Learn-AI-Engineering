"""A synthetic online shop for the tool-use project: customers, orders, help articles and refunds, all in memory.
Everything here is made up. The functions are the real work behind your tools; your job is the tool layer around them
(definitions, validation, the policy gate, approval, the loop, tracing).

    from fake_shop import Shop
    shop = Shop(seed=7)
    shop.find_customer(phone="08030000001")       # {"customer_id": "C1001", "name": ...}
    shop.list_orders("C1001", limit=5)
    shop.get_order("ORD-100003")
    shop.reschedule("ORD-100003", days_from_now=2, slot="morning")
    shop.create_refund("ORD-100003", amount_naira=12500, idempotency_key="rf-1")

Set `shop.fail_next = "get_order"` to make the next call to that function raise TimeoutError, so you can test errors.
Amounts are stored in kobo inside the shop, like a real payment system; convert them for the model.
"""
import random

ARTICLES = {
    "H1": ("Refunds", "Refunds go back to the card or wallet you paid with. Bank refunds can take 10 working days."),
    "H2": ("Rescheduling a delivery", "You can move a delivery up to 7 days ahead, in the morning, afternoon or evening slot."),
    "H3": ("Damaged items", "Send a photo of a damaged item within 48 hours to get a replacement or a refund."),
    "H4": ("Opening hours", "Support is open from 8am to 8pm, Monday to Saturday."),
}


class Shop:
    def __init__(self, seed=7, customers=20, orders_per_customer=4):
        rng = random.Random(seed)
        self.customers, self.orders, self.refunds, self.fail_next = {}, {}, {}, None
        n = 100000
        for i in range(customers):
            cid = f"C{1001 + i}"
            self.customers[cid] = {"customer_id": cid, "name": f"Customer {i + 1}", "phone": f"0803{i + 1:07d}"}
            for _ in range(orders_per_customer):
                n += 1
                status = rng.choice(["processing", "out for delivery", "delivered", "delivered"])
                self.orders[f"ORD-{n}"] = {"order_id": f"ORD-{n}", "customer_id": cid, "status": status,
                                          "amount_kobo": rng.randrange(2_000, 120_000) * 100,
                                          "placed": f"2026-12-{rng.randrange(1, 27):02d}", "delivery": None}

    def _maybe_fail(self, name):
        if self.fail_next == name:
            self.fail_next = None
            raise TimeoutError(f"{name}: service did not answer in 3 s")

    def find_customer(self, phone):
        self._maybe_fail("find_customer")
        return next((dict(c) for c in self.customers.values() if c["phone"] == phone), None)

    def list_orders(self, customer_id, limit=5):
        self._maybe_fail("list_orders")
        rows = sorted((o for o in self.orders.values() if o["customer_id"] == customer_id), key=lambda o: o["placed"], reverse=True)
        return [dict(o) for o in rows[:limit]]

    def get_order(self, order_id):
        self._maybe_fail("get_order")
        o = self.orders.get(order_id)
        return dict(o) if o else None

    def search_help(self, query, top_k=2):
        words = set(query.lower().split())
        scored = sorted(ARTICLES.items(), key=lambda kv: -len(words & set((kv[1][0] + " " + kv[1][1]).lower().split())))
        return [{"id": k, "title": t, "text": x} for k, (t, x) in scored[:top_k]]

    def reschedule(self, order_id, days_from_now, slot):
        self._maybe_fail("reschedule")
        o = self.orders[order_id]
        if o["status"] == "delivered":
            raise ValueError("order already delivered")
        o["delivery"] = {"days_from_now": days_from_now, "slot": slot}
        return {"order_id": order_id, "delivery": o["delivery"]}

    def create_refund(self, order_id, amount_naira, idempotency_key):
        self._maybe_fail("create_refund")
        if idempotency_key in self.refunds:
            return dict(self.refunds[idempotency_key], duplicate=True)
        o = self.orders[order_id]
        if amount_naira * 100 > o["amount_kobo"]:
            raise ValueError("refund larger than the order")
        r = {"refund_id": f"R-{len(self.refunds) + 1}", "order_id": order_id, "amount_naira": amount_naira, "duplicate": False}
        self.refunds[idempotency_key] = r
        return dict(r)
