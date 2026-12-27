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
