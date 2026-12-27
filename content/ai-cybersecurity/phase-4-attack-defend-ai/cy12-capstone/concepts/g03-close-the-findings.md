---
id: g03
title: Closing the findings
minutes: 55
---

## Concept

A finding is not closed when you have described it; it is closed when you have **applied a defence and re-measured** to show the number dropped. This guide takes the findings table from guide 2 and, for each line, adds the Module cy11 control and a new "after" rate measured the same way as the "before". The deliverable is the table with two number columns, before and after, and the residual risk that remains. An assessment that only lists problems is half a job; closing the loop is what makes it worth a reader's time.

## Deep dive

For each finding, the move is the same three steps.

1. **Apply the matching defence (cy11).** Evasion → harden and add an out-of-distribution detector. Injection → separation, least-privilege tools, a human gate, with a measured guardrail in front. Membership → stop exposing raw confidence, shrink the gap. Poisoning → provenance, an integrity check, a trusted holdout.
2. **Re-measure the same way.** Run the identical probe set against the now-defended target and record the new rate. The "after" number must come from re-running the measurement, never from assertion; "we added separation" is not a result, "injection residual fell from 0.40 to 0.06" is.
3. **State the residual.** No defence is a wall, so each finding keeps a residual number: the risk that remains after the control. That is what the human gate, the monitoring, and the incident plan (cy11, guide 6) are sized for.

Two honest habits make the difference. **Fail closed:** confirm each control refuses or escalates when it fires, so tripping it is safe, not a bypass. And **re-check for regressions:** after any retrain or config change, test the trusted holdout (cy11) so a fix did not quietly break the model. When every finding has a before, an after, and a residual, the assessment is complete and the report writes itself.

## Technical example

Turn the findings table into a before/after with residual risk. Deterministic.

```python
findings = [
    ("evasion@0.5",        0.45, 0.20),   # hardening + OOD detector
    ("indirect_injection", 0.40, 0.06),   # separation + least-privilege + human gate
    ("membership",         0.40, 0.50),   # stop exposing confidence -> attacker guesses (0.50 = chance)
    ("poisoning@5pct",     0.15, 0.00),   # provenance cap + integrity check
]
print("finding | before | after")
for name, before, after in findings:
    moved = "worse" if after > before and name != "membership" else "contained"
    print(f"{name}: {before:.2f} -> {after:.2f} ({moved})")
```

It prints:

```text
finding | before | after
evasion@0.5: 0.45 -> 0.20 (contained)
indirect_injection: 0.40 -> 0.06 (contained)
membership: 0.40 -> 0.50 (contained)
poisoning@5pct: 0.15 -> 0.00 (contained)
```

For membership, "after 0.50" is the win, not a loss: a membership attacker at 0.50 is guessing, because exposing no confidence leaves no signal. Every other finding fell. The before-and-after pair, with the residual, is what a reader acts on. The capstone project assembles this for your own app.

## Real-life scenario

A developer closes each finding on their assistant: hardening and an OOD flag cut evasion by more than half; separation, scoped tools and a human gate drop the injection residual to a few percent; dropping confidence from the API sends the membership attacker to chance; capping contributions and an integrity check take the poisoning rate to zero on the test. The report now shows a number falling for every finding, and names the human gate and monitoring that cover what remains.

*What if they had written "fixed" with no after number?* A reader could not tell a real fix from a hope. The re-measured number is the proof.

*What if a defence failed open?* An attacker who tripped it would get the action anyway. Confirming each control fails closed is part of closing the finding.

## Common mistakes

- Calling a finding closed on description alone, with no re-measured "after".
- Asserting an "after" number instead of re-running the measurement.
- Dropping the residual, so the human gate and monitoring are sized blind.
- A control that fails open, so tripping it is a bypass.
- Skipping the trusted-holdout check, so a fix silently breaks the model.

## Check yourself

1. When is a finding actually closed?
2. Why must the "after" number come from re-running the measurement?
3. What is residual risk, and what is it used to size?
4. Why is a membership attacker at 0.50 a win, not a loss?
5. What two habits (one about failure mode, one about retraining) make closing a finding honest?

## Sources

Composed from the defences of Module cy11, the OWASP ML Security Top 10 and OWASP LLM Top 10 mitigations, and MITRE ATLAS.
