"""Writes a synthetic help centre and a golden set for the project. Every text is made up.

    python make_helpdesk.py --seed 7 --out data/

Writes data/articles.jsonl ({"id", "title", "body", "lang", "category", "region"}, about 2,000 rows) and data/golden.jsonl
({"query_id", "query", "relevant": {article_id: grade}, "kind"}). The golden set mixes question-style queries,
exact-code queries and filtered queries, so you can report each kind separately.
"""
import argparse
import json
import random
from pathlib import Path

TOPICS = {
    "delivery": [("Where is my parcel?", "If your package has not arrived, check the tracking page. Riders deliver between 9am and 6pm."),
                 ("My delivery is late", "Deliveries can be delayed by weather or traffic. If you are still waiting after 3 days, contact us."),
                 ("Changing the delivery address", "You can move your delivery to another street or area until the rider has collected it.")],
    "payments": [("I was charged twice", "If your card was debited twice, the second charge is usually reversed within 5 working days."),
                 ("Paying with bank transfer or USSD", "We accept card, bank transfer and USSD payments. Wallet payments arrive instantly."),
                 ("Getting a refund", "Refunds go back to the card or wallet you paid with. Bank refunds can take 10 days.")],
    "account": [("I forgot my password", "Use Reset password on the sign-in page. A code is sent to your phone."),
                ("My account is locked", "After 5 wrong PIN attempts your account is locked for 30 minutes."),
                ("Closing my account", "To close your account, cancel any active orders first, then choose Close account.")],
    "returns": [("My item arrived damaged", "Take a photo of the damaged or broken item and send it within 48 hours."),
                ("Returning the wrong item", "If you received the wrong item, we collect it for free and send the right one."),
                ("Cancelling an order", "You can cancel an order until it is packed. After that, return it instead.")],
}
FR = {"Where is my parcel?": ("Où est mon colis ?", "Si votre colis n'est pas arrivé, consultez la page de suivi."),
      "I was charged twice": ("J'ai été débité deux fois", "Si votre carte a été débitée deux fois, le second débit est annulé sous 5 jours."),
      "I forgot my password": ("J'ai oublié mon mot de passe", "Utilisez Réinitialiser sur la page de connexion.")}
QUERIES = {
    "Where is my parcel?": ["my package never came", "parcel not delivered yet", "where my order dey"],
    "My delivery is late": ["delivery delayed for days", "rider is very slow"],
    "Changing the delivery address": ["I moved, change address", "deliver to another area"],
    "I was charged twice": ["money debited two times", "double charge on my card"],
    "Paying with bank transfer or USSD": ["can I pay with ussd", "bank transfer payment"],
    "Getting a refund": ["how do I get my money back", "refund to wallet"],
    "I forgot my password": ["cannot log in forgot password", "reset my login"],
    "My account is locked": ["account locked wrong pin", "I am locked out"],
    "Closing my account": ["delete my account", "close account"],
    "My item arrived damaged": ["item came broken", "spoilt goods"],
    "Returning the wrong item": ["they sent the wrong thing", "wrong item delivered"],
    "Cancelling an order": ["stop my order", "cancel order before packing"],
}
REGIONS = ["lagos", "abuja", "kano", "port-harcourt", "enugu"]


NOTICE_WORDS = ["delivery", "payment", "account", "order", "rider", "card", "refund", "area", "app", "update", "service",
                "network", "holiday", "promo", "discount", "hours", "office", "support", "maintenance", "new"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default="data")
    ap.add_argument("--notices", type=int, default=2000, help="distractor notices, to make the index bigger and search harder")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    articles, by_title, n = [], {}, 0

    def add(title, body, lang, cat, region):
        nonlocal n
        n += 1
        articles.append({"id": f"A{n:05d}", "title": title, "body": body, "lang": lang, "category": cat, "region": region})
        return f"A{n:05d}"

    for cat, items in TOPICS.items():
        for title, body in items:
            by_title[title] = add(title, body, "en", cat, "all")
            if title in FR:
                by_title["fr:" + title] = add(*FR[title], "fr", cat, "all")
    for _ in range(30):                                          # order-specific pages, found by their code
        code = f"ORD-{rng.randrange(100000, 999999)}"
        by_title[code] = add(f"Order {code}", f"Status page for order {code}. Delivered by courier.", "en", "orders", rng.choice(REGIONS))
    for _ in range(a.notices):                                   # near-topic noise: shares words with real articles, answers nothing
        region = rng.choice(REGIONS)
        words = rng.sample(NOTICE_WORDS, 6)
        add(f"Notice for {region}", f"Service notice for {region}: {' '.join(words)}.", "en", "notices", region)
    golden, q = [], 0
    for title, qs in QUERIES.items():
        for text in qs:
            q += 1
            golden.append({"query_id": f"Q{q:03d}", "query": text, "relevant": {by_title[title]: 2}, "kind": "question"})
    for code in [k for k in by_title if k.startswith("ORD-")][:10]:
        q += 1
        golden.append({"query_id": f"Q{q:03d}", "query": code, "relevant": {by_title[code]: 2}, "kind": "code"})
    for title in FR:
        q += 1
        golden.append({"query_id": f"Q{q:03d}", "query": FR[title][0], "relevant": {by_title["fr:" + title]: 2},
                       "kind": "filtered", "where": {"lang": "fr"}})
    rng.shuffle(articles)
    (out / "articles.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in articles))
    (out / "golden.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in golden))
    print(f"wrote {len(articles)} articles and {len(golden)} golden queries to {out}/ (synthetic data)")


if __name__ == "__main__":
    main()
