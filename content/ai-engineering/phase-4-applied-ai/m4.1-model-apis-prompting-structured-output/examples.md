# Worked examples: Model APIs, prompting and structured output

## Example 1. What to do with each failure

| What happened | Action |
|---|---|
| 429, `Retry-After: 2` | wait at least 2 s, retry |
| 503 three times in a row | give up after the retry budget, show "try again" |
| 401 | stop, alert: the key is wrong, expired or revoked |
| 400 "max tokens too large" | fix the request; never retry |
| stop reason: length limit | the answer is cut; raise the limit or ask for less |
| refusal | do not parse; show a safe message, log it |

**Scenario.** *Your logs show 2,000 retries of 401 overnight.* Someone rotated the key. Without the rule "never retry 401", the logs said "temporary errors" all night.

## Example 2. The cost of a feature, before you build it

1,200 input tokens and 250 output tokens per request, 50,000 requests a day, with example prices:

```python
# Example prices in dollars per million tokens, made up for the arithmetic.
price_in, price_out = 0.40, 1.60
per_request = (1200 * price_in + 250 * price_out) / 1e6
print(f"${per_request:.5f} per request, ${per_request * 50_000:.2f} per day, ${per_request * 50_000 * 30:,.0f} per month")
```

It prints:

```text
$0.00088 per request, $44.00 per day, $1,320 per month
```

**Scenario.** *The product manager wants to add the last 20 messages of history to each request.* At about 60 tokens each, that is 1,200 more input tokens and roughly 55% more cost per request. Is the better answer worth it? Measure it before you decide.

## Example 3. A repair conversation

| Role | Content |
|---|---|
| system | Turn the message into a ticket. JSON: category, urgency (1 to 5), summary, order_id. |
| user | My cake never arrived and the party is today!! ORD-120934 |
| assistant | `{"category": "delivery", "urgency": 9, "summary": "Cake not delivered", "order_id": "ORD-120934"}` |
| user | Your last reply was not valid. - urgency: Input should be less than or equal to 5. Reply with only the corrected JSON object. |
| assistant | `{"category": "delivery", "urgency": 5, "summary": "Cake not delivered", "order_id": "ORD-120934"}` |

**Scenario.** *The model keeps answering urgency 9 for every angry message.* That is a prompt problem, not a repair problem: explain the scale in the system prompt ("5 = needed today"), and watch the repair rate fall.

## Example 4. Regression cases for a summary prompt

| Case | Assertions |
|---|---|
| long angry message | at most 30 words; contains the order number |
| message in Pidgin | at most 30 words; written in English |
| message with a phone number | does not contain the phone number |
| empty message | equals "No content." |

**Scenario.** *A new model version writes nicer summaries but repeats phone numbers.* The third case fails before release, and nobody's number ends up in a dashboard.

## Example 5. One wrapper, many providers

| Your wrapper's field | OpenAI Responses | Anthropic Messages |
|---|---|---|
| `system` | `instructions` | `system` |
| `messages` | `input` | `messages` |
| `max_output` | `max_output_tokens` | `max_tokens` |
| `stopped_because` | `status` and incomplete details | `stop_reason` |

**Scenario.** *Your main provider has an outage.* With one adapter per provider behind the same interface, switching is a config change, and your regression tests tell you within minutes whether the other model is good enough for each prompt.

## Example 6. Why a long chat costs more every turn

The model remembers nothing, so every turn sends the whole conversation again (lesson 1). Here is a bakery chat where the customer asks the same short question twenty times, counted with the rough rule of four characters per token.

```python
def tokens(text):
    return max(1, (len(text) + 3) // 4) + 4        # about 4 characters a token, plus 4 per message


system = {"role": "system", "content": "You answer for Ada's Bakery in Ikeja. Be brief and polite."}
question = "Can I change the icing on my order to chocolate, please?"
answer = "Yes, you can change it until 6 p.m. the day before delivery."

history = [system]
for turn in range(1, 21):
    history.append({"role": "user", "content": question})
    sent = sum(tokens(m["content"]) for m in history)
    history.append({"role": "assistant", "content": answer})
    if turn in (1, 5, 10, 20):
        print(f"turn {turn:2}: {sent:4} input tokens sent")

total = 0
history = [system]
for turn in range(1, 21):
    history.append({"role": "user", "content": question})
    total += sum(tokens(m["content"]) for m in history)
    history.append({"role": "assistant", "content": answer})
print("a 20-turn chat sends", total, "input tokens in all")
```

It prints:

```text
turn  1:   37 input tokens sent
turn  5:  185 input tokens sent
turn 10:  370 input tokens sent
turn 20:  740 input tokens sent
a 20-turn chat sends 7770 input tokens in all
```

The twentieth turn sends twenty times as much as the first, and the whole chat sends 7,770 tokens although the customer typed about 300. The cost of a chat grows with the square of its length, not in a straight line.

**Scenario.** *A customer keeps a support chat open all afternoon.* Without a limit, each new question costs more than the one before. Exercise 5 gives you `trim_history`, which keeps the system message and only the newest turns that fit a budget.

*What if* the chat also attached a 2,000-token order history to the system message? Every turn would pay for it again, so it would add 40,000 tokens to this chat. That is where prompt caching (lesson 2) earns its money: a long, unchanged beginning is cheaper the second time.

## Example 7. Retries with jitter, against a model that fails on purpose

A fake model is just a function. This one fails with the statuses you plan, then answers. The sleep is injected, so the example records the waits instead of waiting, and the random numbers come from a seeded generator, so you get the same waits every time.

```python
import random


class APIError(Exception):
    def __init__(self, status):
        super().__init__(f"HTTP {status}")
        self.status = status


def flaky_model(script):
    """A fake model: fails with the planned statuses, then answers."""
    plan = list(script)

    def call(prompt):
        if plan:
            raise APIError(plan.pop(0))
        return f"answer to {prompt!r}"
    return call


def call_with_retries(call, prompt, sleep, rng, max_retries=3, base=0.5, cap=8.0):
    for attempt in range(max_retries + 1):
        try:
            return call(prompt)
        except APIError as e:
            if e.status not in (429, 500, 503) or attempt == max_retries:
                raise
            wait = min(cap, base * 2 ** attempt) * (0.5 + 0.5 * rng.random())
            sleep(wait)


waits = []
rng = random.Random(7)
print(call_with_retries(flaky_model([503, 429]), "opening hours", waits.append, rng))
print("waited", [round(w, 2) for w in waits])

waits.clear()
try:
    call_with_retries(flaky_model([401]), "opening hours", waits.append, rng)
except APIError as e:
    print("gave up at once on", e, "after", len(waits), "waits")

waits.clear()
try:
    call_with_retries(flaky_model([503] * 9), "opening hours", waits.append, rng)
except APIError as e:
    print("gave up on", e, "after", len(waits), "waits:", [round(w, 2) for w in waits])
```

It prints:

```text
answer to 'opening hours'
waited [0.33, 0.58]
gave up at once on HTTP 401 after 0 waits
gave up on HTTP 503 after 3 waits: [0.41, 0.54, 1.54]
```

Three cases, three behaviours: two busy errors are retried with growing, jittered waits; a 401 is never retried, because a wrong key stays wrong; and a provider that stays down gets three retries and then an honest error.

**Scenario.** *Your provider has a bad minute at lunchtime.* A thousand clients retry together. With jitter, their retries spread out instead of landing at the same moment and knocking the service down again.

*What if* you retried the 401 as well? Each request would wait about 2.5 seconds before failing anyway, and your logs would say "temporary error" while the real problem, a revoked key, went unnoticed. This is Example 1 in code.

## Example 8. A prompt with a version number

A prompt template lives under a name and a version, so every answer can be traced to the exact words that produced it (lesson 5). The fake model below behaves like a real one does with a vague scale: it invents its own.

```python
import json
from string import Template

PROMPTS = {
    ("ticket", "v1"): Template("Turn this message into JSON with category and urgency (1-5):\n$message"),
    ("ticket", "v2"): Template("Turn this message into JSON with category (billing, delivery, other) "
                               "and urgency (1 = can wait, 5 = needed today):\n$message"),
}


def fake_model(prompt):
    """Pretend model: it only uses the words 'needed today' when the prompt explains the scale."""
    urgent = "today" in prompt.lower()
    explained = "needed today" in prompt
    urgency = 5 if urgent and explained else (9 if urgent else 2)
    return json.dumps({"category": "delivery", "urgency": urgency})


def run(name, version, message):
    prompt = PROMPTS[(name, version)].substitute(message=message)
    reply = json.loads(fake_model(prompt))
    ok = 1 <= reply["urgency"] <= 5
    print(f"{name}@{version}: urgency={reply['urgency']} valid={ok}")


for version in ("v1", "v2"):
    run("ticket", version, "My cake never arrived and the party is today!")

try:
    PROMPTS[("ticket", "v2")].substitute(mesage="typo in the name")
except KeyError as e:
    print("missing value:", e)
```

It prints:

```text
ticket@v1: urgency=9 valid=False
ticket@v2: urgency=5 valid=True
missing value: 'message'
```

Version 1 never says what the numbers mean, so the model answers 9 on a scale of 1 to 5. Version 2 explains the scale, and the answer is valid. `Template.substitute` raises `KeyError` for a misspelt name, so a typo fails in your code instead of reaching the model as the literal text `$message`.

**Scenario.** *A teammate edits the ticket prompt on Friday.* Because the version is in every log line, Monday's odd urgencies can be traced to `ticket@v3` in one query, and rolled back to `v2` by changing one name.

*What if* the prompt were glued together with `+` and f-strings in three different files? Nobody could say which words a given answer came from, and a regression test (exercise 4) would have nothing fixed to test.
