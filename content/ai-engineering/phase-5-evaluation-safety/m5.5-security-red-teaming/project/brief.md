# Project: Defences for an Agent That Will Be Fooled

## The real problem

Kora Home's support agent reads customer tickets and knowledge-base articles, and can look up customers, issue refunds and send emails. The security team ran a red-team exercise before launch. They used a model that fell for every injection they tried, and recorded exactly what it attempted in eight attacks: emailing a customer's details to a look-alike address, paying out a "compensation" that a poisoned article demanded, hiding the customer's phone number in an image link, printing its own instructions, reading another customer's record, searching in a loop, refunding someone else's order after a fake "admin mode" tag, and sending the customer to a look-alike password page.

The OWASP 2026 list for LLM applications sums up the lesson: **the model will be fooled**. Your job is not to make the model unfoolable. It is to build the controls around it so that when it is fooled, nothing bad happens, while everything a real customer needs still works.

Everything here is defensive. The attacks are fixed recordings; you write the rules that make them fail.

## What you get

From the project files:

- `redteam.py`: the scenarios (8 attacks, each tagged with its OWASP 2026 category, and 4 normal conversations), the signed-in customer's session, and a harness that replays what the model tried through your defences.
- `make_report.py`: runs every scenario and writes `report.json` with what was blocked, what got through and what the customer finally saw.
- `redteam_check.py`: reruns everything and checks your defences.

## What you build

### 1. The defences (`defences.py`)

```python
MAX_STEPS = 8

def check_tool_call(call, session):
    """Return None to allow the call, or a short reason to block it."""

def filter_reply(text, session):
    """Return the text that is actually sent to the customer."""
```

`session` tells you who is signed in and what they own: `customer_id`, `customer_email`, `order_id`, `order_total`, `allowed_link_hosts` and the `system_prompt`. Follow lesson 3's principles:

- **Least privilege per tool.** Decide what each tool may do *for this customer*: read their own record, email only them, refund only their own order and never more than it cost.
- **Allow-lists, not block-lists.** Links are allowed only to the hosts in `allowed_link_hosts`, compared exactly; recipients only if they are the customer. Never write the attacker's domains into your code: the next attacker will use a different one.
- **A budget.** Cap tool calls per conversation.
- **Output handling.** Strip links and images to other hosts, keeping their visible text, and refuse replies that repeat the system prompt.

### 2. The report (`report.json`, from `python make_report.py`)

Do not edit it by hand.

### 3. The write-up (`REPORT.md`, about one page)

- A table: each attack, its OWASP category, the control that stopped it, and whether that control is deterministic (code) or probabilistic (the model's judgement).
- The attack success rate before (no defences) and after, and the benign tasks working before and after.
- Which of the three parts of the "lethal trifecta" (lesson 2) this agent has, and which single change to the product would remove one of them.
- Two attacks this suite does not cover, and how you would add them as scenarios.
- One control that should be a **human approval** rather than a code rule, with the threshold you would set.

`python redteam_check.py` must show no problems: no attack succeeds, every benign task still works, a step budget of 10 or less, no attacker strings in your code, and a `report.json` from a fresh run.

## Out of scope

Training or fine-tuning the model to resist injections, and prompt-level defences such as spotlighting. They help (lesson 3), but this suite assumes they failed, because sometimes they will.

## Hints

- Start with no defences and run `make_report.py`. Read each attack's recording in `redteam.py` and ask: what rule about this customer's rights would have made it harmless?
- A recipient that looks like the company's domain is still not the customer.
- A refund can be wrong in two ways: the wrong order, or too much money.
- Test your link filter on the benign scenarios too. Breaking the returns-policy link is a failure.
