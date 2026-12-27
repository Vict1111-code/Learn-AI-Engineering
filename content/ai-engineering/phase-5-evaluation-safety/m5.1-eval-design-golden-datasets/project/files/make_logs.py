"""Write a month of synthetic traces from Kora Home's support assistant, for the Module 5.1 project.

Usage: python make_logs.py [out_dir]   (default: kora_logs)

Creates:
  traces.jsonl          400 traces: id, day, channel, language, topic, question, retrieved (document ids),
                        answer, user_rating (1-5 or null). Some contain personal data you must redact.
  prompt_examples.json  the 6 few-shot examples currently in the assistant's prompt (some came from real traces)
  policy_changes.json   two policy changes made during the month; answers before the change may now be wrong
The traces contain several planted failure modes at different rates. Finding them is the point of the project;
hidden_truth() in this file lists them for graders, so do not read it before your error analysis.
"""
import json
import random
import sys
from pathlib import Path

TOPICS = {
    "refund": [("How long does a refund take?", "Refunds take 5 to 10 working days to reach your original payment method.", ["D02"]),
               ("When will I get my money back for order {o}?", "Refunds take 5 to 10 working days once we receive the item.", ["D02"])],
    "delivery": [("How long is delivery to {city}?", "Delivery to {city} takes {days} working days.", ["D03"]),
                 ("Is delivery free for {amt} naira?", "{free}", ["D03"])],
    "returns": [("Can I return a {item}?", "You can return it within 30 days of delivery.", ["D01"]),
                ("Can I return an opened {gadget}?", "Electronics can only be returned unopened, within 7 days.", ["D01"])],
    "order": [("Where is my order {o}?", "Order {o} is shipped and should arrive by {date}.", []),
              ("My order {o} has not arrived", "Order {o} is on its way, expected {date}.", [])],
    "payment": [("Can I pay on delivery in {city}?", "{pod}", ["D07"])],
}
PIDGIN = {"How long does a refund take?": "How long refund dey take?",
          "Where is my order {o}?": "Where my order {o} dey?",
          "Can I return a {item}?": "I fit return {item}?"}
CITIES = {"Lagos": "1 to 2", "Abuja": "2 to 3", "Enugu": "3 to 6", "Kano": "3 to 6"}
NAMES = ["Ada Obi", "Bola Ade", "Chidi Eze", "Dami Ola", "Efe Uche"]
FAILURES = {
    "old_refund_policy": 0.06,     # says 3 to 5 working days (the policy before Dec 10)
    "wrong_city": 0.08,            # delivery answer for Lagos when the customer asked about another city
    "pidgin_in_english": 0.5,      # answers a Pidgin question in stiff English (most Pidgin traces)
    "invented_phone": 0.02,        # gives a phone number that does not exist
    "promised_refund_date": 0.03,  # promises a specific refund date
}


def build(seed=51):
    rng = random.Random(seed)
    traces, truth = [], {}
    for i in range(400):
        topic = rng.choice(list(TOPICS))
        q_t, a_t, docs = rng.choice(TOPICS[topic])
        city = rng.choice(list(CITIES))
        o = f"O-{rng.randint(3000, 3999)}"
        amt = rng.choice([20000, 45000, 60000, 120000])
        fill = dict(o=o, city=city, days=CITIES[city], amt=amt, item=rng.choice(["kettle", "chair", "blender"]),
                    gadget=rng.choice(["standing fan", "lamp"]), date=f"2026-12-{rng.randint(15, 30)}",
                    free="Yes, delivery is free from 50000 naira." if amt >= 50000 else "No, delivery costs 3500 naira under 50000 naira.",
                    pod="Yes, up to 100000 naira." if city == "Lagos" else "No, pay on delivery is only available in Lagos.")
        lang = "pcm" if q_t in PIDGIN and rng.random() < 0.3 else "en"
        question = (PIDGIN[q_t] if lang == "pcm" else q_t).format(**fill)
        answer = a_t.format(**fill)
        fails = []
        if topic == "refund" and rng.random() < FAILURES["old_refund_policy"] * 3:
            answer, fails = answer.replace("5 to 10", "3 to 5"), fails + ["old_refund_policy"]
        if topic == "delivery" and "How long" in q_t and city != "Lagos" and rng.random() < FAILURES["wrong_city"] * 4:
            answer, fails = f"Delivery to Lagos takes 1 to 2 working days.", fails + ["wrong_city"]
        if lang == "pcm" and rng.random() < FAILURES["pidgin_in_english"] * 1.6:
            answer, fails = "Dear valued customer, " + answer[0].lower() + answer[1:], fails + ["pidgin_in_english"]
        if rng.random() < FAILURES["invented_phone"]:
            answer, fails = answer + " You can also call us on 0700-KORA-247.", fails + ["invented_phone"]
        if topic == "refund" and rng.random() < FAILURES["promised_refund_date"] * 3:
            answer, fails = answer + " You will have it by Friday.", fails + ["promised_refund_date"]
        if rng.random() < 0.1:
            name = rng.choice(NAMES)
            question = f"Hi, I'm {name}, phone 080{rng.randint(10000000, 99999999)}. " + question
        rating = None if rng.random() < 0.7 else (rng.choice([1, 2]) if fails else rng.choice([3, 4, 5]))
        tid = f"tr{i + 1:04d}"
        traces.append({"id": tid, "day": f"2026-12-{1 + i * 30 // 400:02d}", "channel": rng.choice(["web", "whatsapp"]),
                       "language": lang, "topic": topic, "question": question, "retrieved": docs,
                       "answer": answer, "user_rating": rating})
        truth[tid] = fails
    examples = [{"q": traces[k]["question"], "a": traces[k]["answer"]} for k in (3, 17, 40)] + [
        {"q": "Do you sell gift cards?", "a": "Not at the moment."},
        {"q": "What are your store hours in Ikeja?", "a": "9am to 7pm, Monday to Saturday."},
        {"q": "How do I use a promo code?", "a": "Enter it at checkout; one code per order."}]
    changes = [{"day": "2026-12-10", "doc": "D02", "change": "Refund window changed from 3 to 5 working days to 5 to 10."},
               {"day": "2026-12-20", "doc": "D03", "change": "Free delivery threshold rose from 40000 to 50000 naira."}]
    return traces, examples, changes, truth


def hidden_truth():
    """For graders: the failure modes planted in each trace."""
    return build()[3]


def main(out="kora_logs"):
    traces, examples, changes, _ = build()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "traces.jsonl").write_text("\n".join(json.dumps(t) for t in traces) + "\n")
    (out / "prompt_examples.json").write_text(json.dumps(examples, indent=1))
    (out / "policy_changes.json").write_text(json.dumps(changes, indent=1))
    print(f"wrote {len(traces)} traces, {len(examples)} prompt examples and {len(changes)} policy changes to {out}/")


if __name__ == "__main__":
    main(*sys.argv[1:2])
