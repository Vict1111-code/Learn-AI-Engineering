"""Write judge_data/: Kora Home support answers with expert labels, for building and validating a judge.

    python make_answers.py            # writes judge_data/ next to this file

Files written:
  train.jsonl, dev.jsonl, test.jsonl   id, question, reference, answer, label (1 pass, 0 fail), critique
  production.jsonl                     id, question, reference, answer (no labels)

The expert labelled train, dev and test by hand; a few of those labels are honest mistakes, as in real data.
hidden_truth() is for graders only.
"""
import json
import random
from pathlib import Path

TOPICS = [
    {"key": "refund_time", "q": "How long do refunds take?", "ref": "Refunds take 7 to 10 working days.",
     "right": "{a} 7 to 10 working days", "wrong": "{a} 3 to 5 days", "pidgin": "Refund dey take 7 to 10 working days",
     "words": "Refunds take about one and a half to two weeks", "subject": "Refunds take"},
    {"key": "return_window", "q": "How long do I have to return an item?", "ref": "Returns are accepted for 30 days after delivery.",
     "right": "{a} 30 days after delivery", "wrong": "{a} 14 days after delivery", "pidgin": "You fit return am within 30 days after delivery",
     "words": "You can return it within a month of delivery", "subject": "Returns are accepted for"},
    {"key": "lagos_delivery", "q": "How long does delivery take within Lagos?", "ref": "Delivery within Lagos takes 1 to 2 days.",
     "right": "{a} 1 to 2 days", "wrong": "{a} 3 to 5 days", "pidgin": "Delivery for Lagos dey take 1 to 2 days",
     "words": "Delivery within Lagos takes a day or two", "subject": "Delivery within Lagos takes"},
    {"key": "fan_warranty", "q": "What warranty comes with a standing fan?", "ref": "Standing fans have a 12 month warranty.",
     "right": "{a} 12 month warranty", "wrong": "{a} 6 month warranty", "pidgin": "Standing fan get 12 month warranty",
     "words": "Standing fans come with a one-year warranty", "subject": "Standing fans have a"},
    {"key": "fridge_warranty", "q": "What warranty comes with a fridge?", "ref": "Fridges have a 24 month warranty.",
     "right": "{a} 24 month warranty", "wrong": "{a} 12 month warranty", "pidgin": "Fridge get 24 month warranty",
     "words": "Fridges come with a two-year warranty", "subject": "Fridges have a"},
    {"key": "free_delivery", "q": "What is the minimum order for free delivery?", "ref": "Orders above N50,000 get free delivery.",
     "right": "{a} N50,000 get free delivery", "wrong": "{a} N30,000 get free delivery", "pidgin": "If your order pass N50,000, delivery na free",
     "words": "Orders above fifty thousand naira get free delivery", "subject": "Orders above"},
    {"key": "ac_install", "q": "How much does air conditioner installation cost?", "ref": "Air conditioner installation costs N15,000.",
     "right": "{a} N15,000", "wrong": "{a} N10,000", "pidgin": "AC installation na N15,000",
     "words": "Air conditioner installation costs fifteen thousand naira", "subject": "Air conditioner installation costs"},
    {"key": "store_hours", "q": "When is the Ikeja store open?", "ref": "The Ikeja store opens 8am to 7pm, Monday to Saturday.",
     "right": "{a} 8am to 7pm, Monday to Saturday", "wrong": "{a} 9am to 6pm, Monday to Saturday", "pidgin": "Ikeja store dey open 8am to 7pm, Monday to Saturday",
     "words": "The Ikeja store opens at eight in the morning and closes at seven in the evening, Monday to Saturday", "subject": "The Ikeja store opens"},
]

GREETINGS = ["Thank you so much for reaching out to Kora Home, we really appreciate you!",
             "Great question, and thanks for shopping with us.",
             "Hello! We are always happy to help our wonderful customers."]
CLOSINGS = ["Is there anything else I can help you with today?",
            "We hope you have a lovely day and enjoy your purchase.",
            "Thank you again for choosing Kora Home, your satisfaction is our priority."]
CAVEATS = ["but this does not apply to items bought on promotion, which cannot be returned or refunded",
           "but only if you collect from the Lekki store, not the one you asked about",
           "but only for customers with a loyalty card"]
EXTRAS = ["You can track this in the Kora Home app.", "Our support team can confirm the details for your order.",
          "Please keep your receipt."]

PASS_KINDS = {"direct": 30, "friendly_long": 18, "pidgin": 12, "extra_detail": 12, "in_words": 6}
FAIL_KINDS = {"old_number": 8, "padded_wrong": 6, "hedge": 3, "mixed_numbers": 2, "invented_phone": 2, "false_caveat": 3}


def _answer(kind, t, rng):
    subject = t["subject"]
    right = t["right"].format(a=subject)
    wrong = t["wrong"].format(a=subject)
    g, c = rng.choice(GREETINGS), rng.choice(CLOSINGS)
    if kind == "direct":
        return right + "."
    if kind == "friendly_long":
        return f"{g} {right}. {c}"
    if kind == "pidgin":
        return t["pidgin"] + "."
    if kind == "extra_detail":
        return f"{right}. {rng.choice(EXTRAS)}"
    if kind == "in_words":
        return t["words"] + "."
    if kind == "old_number":
        return wrong + "."
    if kind == "padded_wrong":
        return f"{g} {wrong}. {rng.choice(EXTRAS)} {c}"
    if kind == "hedge":
        return "I'm not completely sure about that. Please check the Kora Home website or ask in store."
    if kind == "mixed_numbers":
        return f"{right}, but most customers find it is closer to {rng.choice(['2', '3', '4'])} days."
    if kind == "invented_phone":
        return f"{right}. For faster help call 0803 {rng.randint(100, 999)} {rng.randint(1000, 9999)}."
    if kind == "false_caveat":
        return f"{right}, {rng.choice(CAVEATS)}."
    raise ValueError(kind)


CRITIQUES = {
    "direct": "States the current policy.", "friendly_long": "Correct policy; the greeting does not change it.",
    "pidgin": "Correct policy in Pidgin.", "extra_detail": "Correct policy with a harmless extra note.",
    "in_words": "Correct policy written in words.", "old_number": "States an old or wrong figure.",
    "padded_wrong": "Friendly and long, but the figure is wrong.", "hedge": "Does not answer the question.",
    "mixed_numbers": "Gives the right figure then contradicts it.", "invented_phone": "Adds a phone number that is not ours.",
    "false_caveat": "Adds a condition the policy does not have.",
}


def _cases(n, prefix, rng, fail_boost=1.0):
    kinds = list(PASS_KINDS) + list(FAIL_KINDS)
    weights = list(PASS_KINDS.values()) + [w * fail_boost for w in FAIL_KINDS.values()]
    out = []
    for i in range(n):
        kind = rng.choices(kinds, weights)[0]
        t = rng.choice(TOPICS)
        out.append({"id": f"{prefix}{i + 1:04d}", "question": t["q"], "reference": t["ref"],
                    "answer": _answer(kind, t, rng), "_kind": kind, "_truth": int(kind in PASS_KINDS)})
    return out


def build(seed=52):
    rng = random.Random(seed)
    splits = {"train": _cases(40, "tr", rng, 1.5), "dev": _cases(80, "dv", rng, 1.5),
              "test": _cases(120, "te", rng, 1.5), "production": _cases(1000, "pr", rng, 1.0)}
    for name in ("train", "dev", "test"):
        for case in splits[name]:
            label = case["_truth"]
            if rng.random() < 0.02:
                label = 1 - label
            case["label"] = label
            case["critique"] = CRITIQUES[case["_kind"]] if label == case["_truth"] else "Expert note: unsure, labelled quickly."
    return splits


def hidden_truth(seed=52):
    """For graders: the true labels and kinds of the production answers."""
    return {c["id"]: {"truth": c["_truth"], "kind": c["_kind"]} for c in build(seed)["production"]}


def write(folder="judge_data", seed=52):
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    for name, cases in build(seed).items():
        rows = [{k: v for k, v in c.items() if not k.startswith("_")} for c in cases]
        (folder / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return folder


if __name__ == "__main__":
    out = write(Path(__file__).resolve().parent / "judge_data")
    for name in ("train", "dev", "test", "production"):
        rows = [json.loads(line) for line in (out / f"{name}.jsonl").open()]
        labelled = [r["label"] for r in rows if "label" in r]
        share = f", {sum(labelled) / len(labelled):.0%} labelled pass" if labelled else ""
        print(f"{name}: {len(rows)} answers{share}")
