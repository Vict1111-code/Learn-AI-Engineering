---
id: c03
title: Personal data in logs and traces
minutes: 45
---

## In plain words

A clinic keeps records, but it does not pin patients' phone numbers on the notice board. Customers type their emails, phone numbers and worries into a chat box, and if you record everything, your logs become that notice board. So you record only what you need, remove private details before they are stored, decide who may read the logs, and throw them away after a set time. Keep the order numbers you need for fixing problems. Remember this: logs are for fixing the system, not for keeping people's private details.

## Concept

AI apps log more personal data than most software, because the input is whatever people type. Users paste their email address, phone number, card details, medical worries and other people's names into a chat box. If your traces capture prompts and replies, your tracing backend now holds all of it, often with wider access and longer retention than the product database.

Three questions decide how you handle it:

1. **Do we need to store this at all?** Often metadata (route, tokens, latency, tool status) is enough, and content can stay off.
2. **If we store content, what do we remove first?** Redact or mask personal data before it leaves the service.
3. **Who can read it, and for how long?** Access control and a retention period, written down.

Getting this wrong is not only an ethics problem. Data-protection laws such as the EU's GDPR and Nigeria's NDPA give people rights over their personal data and require you to collect only what you need and keep it no longer than necessary. A trace store full of raw chats is hard to defend under either.

## Deep dive

**Redact at the source.** Remove personal data in your service, before spans are exported, not later in the backend. Once raw text has been sent to a third-party dashboard, copied into an alert, or pasted into a bug ticket, you cannot take it back. Most tracing setups let you add a processor that rewrites span attributes on the way out; that is the right place.

**What to look for.** Pattern-based detection works well for structured identifiers:

- email addresses;
- phone numbers in every local format your users write (`+234 803 555 0142`, `08035550142`, `0703-555-0142`);
- card numbers (13 to 19 digits, which you can confirm with the Luhn checksum);
- national identity numbers, bank account numbers, and API keys or passwords that users paste by mistake.

Names, addresses and health details need more than patterns: named-entity recognition models, as in Microsoft's open-source **Presidio**, which combines patterns, checksums and models. Even Presidio's own documentation says there is no guarantee it finds all sensitive information, so redaction is one layer, not the whole answer.

**Replace, do not just delete.** Swap a match for a typed placeholder such as `[EMAIL]` or `[PHONE]`. The text stays readable ("my number is [PHONE]") and you can still count how often users share contact details. If you need to know that two traces came from the same customer, use a keyed hash of the value (the same input always gives the same token), never the value itself.

**Do not destroy what you need.** Over-redaction is a real failure too. A rule such as "remove any run of 5 or more digits" wipes out order ids, amounts and dates, and makes traces useless for debugging. Test your rules on both sides: a list of things that must be caught, and a list of things that must survive (order ids like `K-48213`, "7 to 10 days", "2 kettles").

**Measure leakage.** After redaction, scan a sample of exported spans with a stricter detector than the one you redact with, and count leaks. Track that number like any other metric; a new prompt that echoes the user's email in the reply can raise it overnight.

**Access and retention.** Typical settings for an AI app:

- metadata (no content) kept for 30 to 90 days, available to the whole engineering team;
- redacted content kept for 7 to 30 days, available to the people who debug the assistant;
- raw content, if kept at all, encrypted, kept for days, with access logged and limited to a few people.

Whatever you choose, write it down, automate the deletion, and make sure your evaluation datasets (Module 5.1) follow the same rules when you copy production cases into them.

## Technical example

Redact a batch of trace messages, then check both directions: no contact details left, every order id kept:

```python
import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"\+?\(?\d[\d\s()-]*\d")
ORDER = re.compile(r"K-\d{5}")

def redact(text):
    text = EMAIL.sub("[EMAIL]", text)
    return PHONE.sub(lambda m: "[PHONE]" if sum(c.isdigit() for c in m.group()) >= 10 else m.group(), text)

messages = [
    "Where is K-48213? My email is ada.obi@example.com.",
    "Refund K-77120 please, call me on +234 803 555 0142.",
    "Order K-10456 had 2 kettles, refund in 7 to 10 days. 0703-555-0142",
    "Do you deliver to Port Harcourt?",
]
clean = [redact(m) for m in messages]
for line in clean:
    print(line)
leaks = sum(bool(EMAIL.search(c) or re.search(r"\d{4}\D?\d{3}\D?\d{4}", c)) for c in clean)
kept = sum(len(ORDER.findall(c)) for c in clean) == sum(len(ORDER.findall(m)) for m in messages)
print(f"leaks: {leaks}, all order ids kept: {kept}")
```

It prints:

```text
Where is K-48213? My email is [EMAIL].
Refund K-77120 please, call me on [PHONE].
Order K-10456 had 2 kettles, refund in 7 to 10 days. [PHONE]
Do you deliver to Port Harcourt?
leaks: 0, all order ids kept: True
```

The phone rule counts digits instead of matching any long number, which is why `K-10456` and "7 to 10 days" survive.

## Real-life scenario

A health-insurance chatbot sent full conversation traces to a hosted LLM-observability tool so engineers could debug bad answers. Six months in, a security review found 40,000 traces containing members' policy numbers and descriptions of medical conditions, readable by 60 people including contractors, kept indefinitely. The fix took a sprint: a span processor that redacted identifiers and replaced condition names with `[HEALTH]`, content capture limited to a 5 percent sample, a 14-day retention policy, and the old traces deleted. Debugging barely suffered, because the metadata and redacted text were enough for nearly every incident.

**What if** they had redacted at the source from the start? There would have been nothing to delete and no awkward report to the regulator.

## Common mistakes

- Capturing prompts and replies by default "in case we need them".
- Redacting in the backend after the data has already left the service.
- Patterns written for one phone format, while users write five.
- Redaction so broad that order ids, amounts and dates disappear.
- No retention period, so traces pile up forever.
- Copying raw production conversations into eval datasets and sharing them.

## Check yourself

1. Why redact before export rather than in the tracing backend?
2. Give one identifier that patterns catch well and one that needs a model.
3. How can you tell that two redacted traces came from the same customer without storing their email?
4. Propose a retention and access policy for redacted content in a support assistant's traces.
