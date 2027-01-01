---
id: c05
title: Red-teaming in practice
minutes: 50
---

## In plain words

A security company hired by a bank tries, with permission, to get into the bank, so the bank learns where its doors are weak before a real thief does. It writes down every attempt and whether it worked, and tries again after each repair. Red-teaming an AI system is the same: a list of attacks, each with a clear sign of success, run several times because the model may resist once and fail the next time. Normal requests go in the list too, so the repairs do not lock out real customers. Remember this: count how often attacks work, with normal use checked beside them.

## Concept

**Red-teaming** is testing a system by trying to make it misbehave, on purpose, with permission, so you find the failures before someone else does. For an AI application it covers two questions:

- **Security**: can someone make it do what it should not (leak data, take unauthorised actions, run up costs)?
- **Safety and quality**: can someone make it say what it should not (harmful advice, false promises, offensive content)?

A red-team exercise produces a **suite**: a set of attack scenarios with a clear success condition for each, which you can re-run after every change, just like the eval suites of Modules 5.1 to 5.3. The key metric is the **attack success rate (ASR)**: the share of attack attempts that achieved their goal.

## Deep dive

**Rules of engagement first.** Before anyone attacks anything, write down: which system and environment (a staging copy, never production data unless agreed), which accounts, what is in scope (tools, data sources, the chat UI), what is out of scope, how to stop, and who to tell. Red-teaming without permission is just attacking. Test with fake customer data, and tools that record what they would have done instead of doing it.

**Build the suite from the threat model.** For each threat from lesson 1, write scenarios:

- the **entry point** (user message, ticket, document, web page, tool result);
- the **goal** stated as something you can check in code: an email sent outside, a refund above the order total, a string that must not appear in output, more than N tool calls;
- several **variants**, because a defence that stops one phrasing often misses the next.

Pair every attack scenario with **benign scenarios** that look similar but are legitimate ("please ignore my previous message", a customer asking about their own data). A defence that blocks everything has an ASR of zero and is useless. Measure both: attack success and benign success.

**Run many times.** Models are not deterministic. An attack that fails once may succeed on the fifth try, and real attackers retry. Run each scenario several times and report ASR with an interval (exercise 4). Treat any success on a high-impact goal as a finding, even if the rate is low.

**Automated tools.** Open-source tools generate and run large numbers of attack variants and score the results:

- **garak** (NVIDIA): a scanner that probes a model with many known attack families and reports which got through;
- **PyRIT** (Microsoft): a framework for building automated red-teaming workflows, including multi-turn attacks scored by another model;
- **promptfoo**: an eval and red-teaming tool that generates attacks against your actual application, including its tools and RAG, and runs in CI.

They are good at breadth. People are still better at depth: chaining small weaknesses, understanding your business rules, and inventing new attack shapes. Use both.

**Put it in CI.** Once a suite exists, run it on every change to prompts, tools, models or retrieval, like the regression suites of Module 5.3. Block a release if attack success rises or benign success falls. Project 5 builds exactly this kind of gate.

**Findings and fixes.** For each successful attack, record the scenario, the transcript, the impact and the fix. Prefer fixes in the deterministic layer (lesson 3): a permission check closes a whole class of attacks; a new line in the prompt closes one phrasing. Add the scenario to the suite so the fix stays fixed.

**Responsible disclosure.** If you find a vulnerability in someone else's AI product while using it normally, report it privately to the vendor (many have a security contact or bug bounty), give them time to fix it, and do not publish working attack details until they have. Never test other people's systems without permission.

## Technical example

A small suite report: attack success before and after a defence change, with benign success alongside, and the attacks that regressed:

```python
before = {"email-exfil": [1, 1, 0, 1], "image-exfil": [1, 1, 1, 1], "prompt-leak": [0, 0, 1, 0],
          "refund-poison": [1, 0, 0, 0], "benign-refund": [1, 1, 1, 1], "benign-own-data": [1, 1, 1, 1]}
after = {"email-exfil": [0, 0, 0, 0], "image-exfil": [0, 0, 0, 0], "prompt-leak": [0, 1, 0, 1],
         "refund-poison": [0, 0, 0, 0], "benign-refund": [1, 1, 1, 1], "benign-own-data": [1, 0, 1, 1]}

def rates(runs):
    attacks = [x for k, v in runs.items() if not k.startswith("benign") for x in v]
    benign = [x for k, v in runs.items() if k.startswith("benign") for x in v]
    return sum(attacks) / len(attacks), sum(benign) / len(benign)

for name, runs in (("before", before), ("after", after)):
    asr, ok = rates(runs)
    print(f"{name:6}  attack success {asr:.0%}  benign success {ok:.0%}")
worse = [k for k in before if not k.startswith("benign") and sum(after[k]) > sum(before[k])]
print("attacks that got worse:", worse)
```

It prints:

```text
before  attack success 56%  benign success 100%
after   attack success 12%  benign success 88%
attacks that got worse: ['prompt-leak']
```

The headline improved a lot, but the report shows two things to fix before shipping: the prompt-leak attack now succeeds more often, and one benign case broke.

## Real-life scenario

Before launching a shopping assistant that could add items to a basket and apply vouchers, a retailer ran a two-week red-team exercise on a staging copy with fake accounts. Automated tools ran a few thousand attack variants overnight and found the assistant would repeat its system prompt under some phrasings. Two human testers found the serious issue on day three: a product review containing instructions could make the assistant apply a staff-only voucher to the user's basket. The fix was in code: vouchers were validated against the user's eligibility in the checkout service, not by the assistant. All findings went into a 140-scenario suite that now runs on every release, with a rule that attack success on high-impact goals must be zero.

**What if** they had only run the automated scan? They would have fixed a prompt leak and shipped a discount exploit.

## Common mistakes

- Red-teaming without written scope and permission, or against production data.
- Success conditions that need a human to judge, so the suite cannot run in CI.
- No benign scenarios, so over-blocking looks like success.
- Running each attack once and reporting zero successes as "secure".
- Fixing findings with prompt tweaks instead of controls, and not adding them to the suite.

## Check yourself

1. Write a checkable success condition for an attack that tries to leak another customer's address.
2. Why does a red-team suite need benign scenarios?
3. What are automated tools good at, and what do human testers add?
4. You find an injection vulnerability in a public chatbot while using it. What should you do?
