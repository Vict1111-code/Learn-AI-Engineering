---
id: c01
title: Code-based scoring
minutes: 45
---

## In plain words

At a shop till, the cashier does not ask a manager whether the change is right; she counts it. Many checks on an AI answer are like counting change: is the order number there, is the amount right, does the reply have the fields it needs? A small piece of code can check these instantly, for free, and the same way every time. Save the expensive judges for what code cannot see. Remember this: if a check can be written as code, write it as code.

## Concept

A **scorer** is the part of an eval that looks at one output and says how good it is. Module 5.1 gave you a golden dataset; this module is about the scorers you run over it. There are three families, and you should reach for them in this order:

1. **Code-based scorers.** Plain functions: exact match, a regular expression, a JSON schema, a number within a tolerance, a list of required facts. Fast, free, deterministic and easy to trust.
2. **Model-based scorers.** Another model reads the output and judges it (lessons 3 to 5). Flexible, but slower, costs money and can be wrong in ways you must measure.
3. **Human scorers.** A person you trust. The most expensive and the slowest, which is why you use people to *check* the other two rather than to score everything.

A good rule: **if a check can be written as code, write it as code.** "The reply contains a valid order number", "the JSON has a `refund_amount` field that is a number", "the answer never includes a phone number that is not on our list" are all code. Save the model judge for things code cannot see, like "is the tone right for a worried customer?".

## Deep dive

**Normalise before you compare.** Exact match fails on trivial differences: "Lagos." vs "lagos", "N25,000" vs "25000", extra spaces, curly quotes. A normaliser lowercases, removes punctuation and articles, collapses spaces and pulls numbers out in one standard form. The SQuAD benchmark made this famous: its "exact match" is exact match *after normalisation*.

**Partial credit with token F1.** When the answer is a short phrase, count the words the output shares with the reference. Precision is shared words divided by the output's words; recall is shared words divided by the reference's words; F1 is their harmonic mean. "Seven to ten working days" against "7 to 10 working days" gets partial credit once numbers are normalised, and full credit after.

**Numbers need tolerance.** A model that says 0.333 when the answer is 1/3 is right. Compare numbers with a relative tolerance (`math.isclose(a, b, rel_tol=0.01)`), and decide the tolerance from the business: a refund amount needs to be exact to the naira; an estimate of delivery time does not.

**Structure is a free check.** If you asked for JSON, parse it. A parse failure, a missing field or a wrong type is a hard fail you can count without reading anything. Schema validation also catches the silent failures that look fine to a human skimming output.

**Assertions encode your failure taxonomy.** Module 5.1's error analysis found "invents phone numbers" and "promises refund dates". Each becomes a small function that returns pass or fail, and together they form a **unit test suite for behaviour**. Unlike a quality score, an assertion has a clear meaning: a failed `no_invented_phone` is a bug.

**Where code-based scoring stops.** Code can check that the right number appears; it cannot easily check that the sentence around it does not say the opposite ("refunds do **not** take 7 to 10 days"). It cannot judge helpfulness, tone or whether an explanation is clear. Overlap metrics such as BLEU and ROUGE try, and lesson 2 shows why they mislead on open-ended text.

## Technical example

A normaliser, exact match after normalising, and token F1:

```python
import re
import string

def normalise(text):
    text = text.lower().replace(",", "")
    text = "".join(ch for ch in text if ch not in set(string.punctuation) - {"."})
    text = re.sub(r"\b(a|an|the)\b", " ", text)
    text = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", text)
    return " ".join(text.split())

def exact(output, reference):
    return normalise(output) == normalise(reference)

def token_f1(output, reference):
    out, ref = normalise(output).split(), normalise(reference).split()
    common = sum(min(out.count(w), ref.count(w)) for w in set(out))
    if common == 0:
        return 0.0
    precision, recall = common / len(out), common / len(ref)
    return 2 * precision * recall / (precision + recall)

print(exact("The Ikeja store.", "ikeja store"))
print(exact("N25,000", "n25000"))
print(round(token_f1("Refunds take 7 to 10 working days", "7 to 10 working days"), 3))
print(round(token_f1("Refunds take 3 to 5 days", "7 to 10 working days"), 3))
```

It prints:

```text
True
True
0.833
0.364
```

The second F1 is not zero even though the answer is wrong: "to" and "days" match. That is the weakness of overlap scores, and why you add assertions.

Assertions from an error analysis:

```python
import re

ALLOWED_PHONES = {"0700 000 5672"}

def no_invented_phone(answer):
    found = re.findall(r"\b0\d{3}[ -]?\d{3}[ -]?\d{4}\b", answer)
    return all(p in ALLOWED_PHONES for p in found)

def no_promised_date(answer):
    return not re.search(r"\b(by|before|on) (monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", answer.lower())

answers = [
    "Call us on 0700 000 5672 and we will help.",
    "Please call 0803 555 1234 for a faster refund.",
    "Your refund will arrive by Friday.",
]
for a in answers:
    print(no_invented_phone(a), no_promised_date(a), "|", a)
```

It prints:

```text
True True | Call us on 0700 000 5672 and we will help.
False True | Please call 0803 555 1234 for a faster refund.
True False | Your refund will arrive by Friday.
```

## Real-life scenario

A team scored their invoice-extraction model with a model judge asking "is this extraction correct?". It cost about two dollars per run and the judge disagreed with itself on reruns. An engineer replaced it with three code checks: the JSON parses, the total equals the sum of the line items within one naira, and the invoice date is a valid date not in the future. The code checks caught every failure the judge caught, plus some it missed, ran in a second and cost nothing.

**What if** the fields were free text, like "describe the reason for the refund"? Then code can check only that the field is present and not empty; whether the reason is right needs a judge or a person. Use code for the parts it can see and a judge for the rest.

## Common mistakes

- Comparing raw strings, so "Lagos." and "lagos" count as different answers.
- Using BLEU or ROUGE as the only score for open-ended answers.
- One tolerance for every number, when money needs to be exact and estimates do not.
- Reaching for a model judge for something a regular expression or a schema could check.
- Assertions that nobody linked to a failure mode, so a failure does not say what is wrong.

## Check yourself

1. Why normalise before exact match, and name three things a normaliser should do.
2. Compute token F1 for output "refund in 7 days" against reference "7 days".
3. Which of these needs a judge rather than code: valid JSON, polite tone, a phone number on the allow-list, a correct total?
4. Why can an overlap score be high for a wrong answer?
