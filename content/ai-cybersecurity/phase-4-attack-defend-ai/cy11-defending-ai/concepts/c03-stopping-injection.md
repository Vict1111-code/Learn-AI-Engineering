---
id: c03
title: Stopping injection with layers, and measuring what is left
minutes: 55
---

## Concept

You built the pieces in Module cy09 and measured the attack in cy10. Here you assemble them into a layered defence and, crucially, **measure the residual risk**, the attacks that still get through after every layer, because that number is what sizes the human gate. The layers, in order: separate instructions from data so the model never obeys retrieved or user text; put a detector in front as an alarm; give tools least privilege so a slipped instruction cannot do much; and route anything risky to a human. No layer is a wall. The defence works because an attack must beat all of them, and you report the fraction that still does.

## Deep dive

The four layers, each from a place you already know.

- **Separation (cy09).** The system instructions, the user's message, and retrieved documents go in clearly separate channels, and the model is told only the system channel is authoritative. This is the strongest single layer, because it attacks the root of injection: the model treating data as instructions.
- **Detection (cy10).** A guardrail flags known attack shapes. Its recall is never 1.0, so it is an alarm that filters the obvious attempts and tells you how much noise the later layers face.
- **Least privilege (cy09).** Tools sit behind an allow-list and a schema, with scopes. Even an instruction that slips through can only call sanctioned actions with validated arguments, so the blast radius is small.
- **Human gate (cy09).** Risky actions (sending, paying, deleting) wait for a person. This is the backstop for everything the earlier layers miss.

The measurement that matters is **residual risk**: run a set of injection probes (direct and indirect) through the whole stack and count how many reach a risky action. A single layer might stop 70%; four layers in series, each catching most of what the previous missed, drive the number that reaches the gate low enough for a human to handle. You report that residual rate and map the stack to the **OWASP LLM** and **MITRE ATLAS** mitigations.

The honest framing: injection is not "solved", it is **contained**. The layers reduce the attacks that reach anything dangerous to a trickle a human can review, and the residual number is the proof. Removing any one layer raises it.

## Technical example

Measure residual risk: what fraction of injection attempts survive separation, then the detector, then reach a tool with no human gate. Deterministic.

```python
attempts = 100
reach_after_separation = 30        # separation alone stops 70
caught_by_detector = 0.6           # detector catches 60% of what reaches it
reach_tools = reach_after_separation * (1 - caught_by_detector)   # 12
# of those, only risky tool-calls matter; a human gate on risky actions catches them
risky_fraction = 0.5               # half the tool-calls are risky and gated
residual = reach_tools * risky_fraction / attempts
print(f"of {attempts} attempts, {reach_tools:.0f} reach a tool; residual past the human gate: {residual:.2%}")
```

It prints:

```text
of 100 attempts, 12 reach a tool; residual past the human gate: 6.00%
```

Each layer cuts the survivors: 100 attempts, 30 past separation, 12 past the detector, and the human gate stands between the risky half and any damage. The residual number is what you report and what the gate must handle. Exercise E03 builds the layered decision (auto / human / refuse).

## Real-life scenario

A team relies on a single injection filter and sends model output straight to tools. A red team measures: most reworded attacks pass. They add separation, least-privilege tools and a human gate on sends, then re-measure: the fraction reaching a risky action without a human drops to a few percent, a queue a person can review.

*What if they kept only the filter?* Residual risk stays high and invisible, because nothing behind the alarm catches what it misses.

*What if they dropped the human gate to go faster?* The residual attacks would reach real actions. The gate is what makes the residual survivable.

## Common mistakes

- One filter treated as the whole defence.
- Reporting "we block injection" with no residual-risk number.
- Testing only direct injection and leaving the indirect path unmeasured.
- Tools with broad privilege, so a slipped instruction does real damage.
- Removing the human gate for speed, so residual attacks reach live actions.

## Check yourself

1. What are the four layers, in order, and which attacks the root of injection?
2. What is residual risk, and why is it the number that matters?
3. Why is a detector an alarm rather than a wall here?
4. How does least privilege shrink the damage of an attack that slips through?
5. Why is injection "contained" rather than "solved"?

## Sources

Composed from the OWASP Top 10 for LLM Applications, MITRE ATLAS mitigations, Simon Willison's writing on layered injection defence, and Modules cy09 and cy10.
