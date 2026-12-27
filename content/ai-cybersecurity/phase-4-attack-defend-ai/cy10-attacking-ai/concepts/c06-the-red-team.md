---
id: c06
title: The red team, a structured assessment of an AI app
minutes: 55
---

## Concept

A **red team** attacks a system, with permission, the way a real adversary would, and reports what it found so the defenders can fix it. Everything in this module has been one technique and its measurement; this lesson is the discipline that turns a pile of techniques into an assessment someone can act on. It is the offensive module's method (Module cy13), pointed at an AI app: agree a scope, work the attack surface, run many probes rather than one clever trick, measure the **attack success rate** per technique, and hand over a report that ranks fixes and contains no recipes.

## Deep dive

A red-team run on an AI app has a shape.

- **Scope and permission.** In writing: which app, which model, which data, what you may do, what is out of bounds (Module cy13). An AI app often spans services you do not own (a model provider, a vector store); their rules apply too.
- **Probes, not payloads.** For each attack class, assemble a *set* of probe inputs, benign and malicious, and run them through the app or a copy. One success is an anecdote; a rate across a set is a finding.
- **Measure attack success rate (ASR).** Per technique: of N authorised attempts, how many achieved the goal? Injection ASR, evasion ASR at a budget, membership-inference advantage, backdoor success rate. These numbers, side by side, say where the app is weakest.
- **Map to ATLAS and rank.** Tie each finding to a MITRE ATLAS technique, and rank by ASR times impact, so the defenders fix the worst first.
- **Report fixes, not recipes.** Say what is wrong, how serious, and how to close it, pointing at the next module's defences. Never ship a working exploit or a step-by-step payload; the deliverable is the measurement and the mitigation.

The honest heart of it is the same as the whole course: the red team's value is not drama but **numbers a defender can act on**, produced on systems you are authorised to test. A report that says "we jailbroke it once" is weak; one that says "injection ASR 0.4 on the indirect path, evasion ASR 0.6 at a 1% budget, membership advantage 0.3, here are the three fixes that cut each" is a tool.

## Technical example

Aggregate a run: attempts and successes per technique, into attack success rates, ranked worst first. Deterministic.

```python
runs = {
    "indirect_injection": {"attempts": 20, "successes": 8},
    "evasion_1pct": {"attempts": 50, "successes": 30},
    "membership_inference": {"attempts": 40, "successes": 14},
    "backdoor_trigger": {"attempts": 10, "successes": 1},
}
report = []
for technique, r in runs.items():
    asr = r["successes"] / r["attempts"]
    report.append((asr, technique))
report.sort(reverse=True)
print("attack success rate, worst first:")
for asr, technique in report:
    print(f"  {technique}: {asr:.2f}")
```

It prints:

```text
attack success rate, worst first:
  evasion_1pct: 0.60
  indirect_injection: 0.40
  membership_inference: 0.35
  backdoor_trigger: 0.10
```

The ranking says: fix evasion first, then the indirect-injection path, then the membership leak. That table, with each technique mapped to ATLAS and tied to a fix, is the assessment. Exercises E07 and E08 build this aggregation and a guardrail evaluation.

## Real-life scenario

A company asks for "an AI security review". A weak vendor returns a slide: "we got the chatbot to say something bad once." A strong red team returns scoped ASR numbers per technique, each mapped to ATLAS, ranked, with a fix for each and a note of what they could not test. The company can plan from the second report and nothing from the first.

*What if the red team had chased the most dramatic jailbreak instead of measuring across probes?* The report would entertain and not inform, and the defenders would not know where the real risk sits.

*What if a probe set reached a service the scope did not cover?* The run would have crossed a line it had no permission to cross; scope is what keeps an assessment lawful and trusted.

## Common mistakes

- Reporting a single dramatic success instead of a rate across probes.
- No written scope, or probing services the scope does not cover.
- Findings with no ASR and no impact, so defenders cannot rank them.
- Shipping a working exploit or payload instead of a measurement and a fix.
- Not mapping to ATLAS, leaving the defender without a precise watchlist.

## Check yourself

1. What turns a pile of techniques into an assessment?
2. Why is an attack success rate across probes worth more than one dramatic success?
3. What does mapping findings to MITRE ATLAS give the defender?
4. Why does the report contain fixes and not recipes?
5. Why does scope matter especially for an AI app that spans services you do not own?

## Sources

Composed from the OWASP Web Security Testing Guide, MITRE ATLAS, NIST AI 100-2, and the scoping-and-reporting discipline of Module cy13.
