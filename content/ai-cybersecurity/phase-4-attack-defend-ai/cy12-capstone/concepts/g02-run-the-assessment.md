---
id: g02
title: Running the assessment
minutes: 55
---

## Concept

With the scope written, you run the assessment: map the attack surface, then measure each class of attack from Module cy10 as a **rate across probes**, not a single dramatic success. This guide is the method, pointed at your own app. Nothing here is new, it is cy10's measurements run in order and recorded, so that by the end you have a table of findings, each with a number and a MITRE ATLAS technique. That table is the raw material the next guide turns into fixes and a report.

## Deep dive

The order matters, because each step narrows the next.

1. **Map the surface.** List the six regions (training data, model, prompt, retrieval, tools, output) and note which have a control and which are open (cy11, guide 1). The open regions are where you probe first.
2. **Probe each class, measure a rate.** For each attack class, assemble a *set* of probes against your owned or synthetic target and record the success rate, not one result:
   - **Evasion:** attack success rate at a fixed, small budget (cy10).
   - **Injection:** the detector's recall, and how many probes reach a risky action (direct and indirect paths both).
   - **Data exposure:** the membership confidence gap and a threshold attacker's accuracy; a canary scan for memorisation.
   - **Poisoning:** the harm-versus-poisoned-fraction curve on a copy, and the integrity check's precision and recall.
3. **Map and record.** Tie each finding to a MITRE ATLAS technique, and record the rate beside it. One success is an anecdote; a rate is a finding.

The deliverable of this guide is a **findings table**: technique, attack success rate, ATLAS id, and a one-line note. You rank it worst-first in the next guide. Run every probe against the copy in scope; a probe that reaches a real user or a third-party service is out of bounds, full stop.

## Technical example

Aggregate a run into a ranked findings table, each line a rate you measured. Deterministic.

```python
findings = {
    "evasion@0.5":        {"attempts": 40, "successes": 18, "atlas": "AML.T0043"},
    "indirect_injection": {"attempts": 25, "successes": 10, "atlas": "AML.T0051"},
    "membership":         {"attempts": 50, "successes": 20, "atlas": "AML.T0024"},
    "poisoning@5pct":     {"attempts": 20, "successes": 3,  "atlas": "AML.T0020"},
}
table = sorted(
    ((f["successes"] / f["attempts"], name, f["atlas"]) for name, f in findings.items()),
    reverse=True,
)
print("finding | ASR | ATLAS")
for asr, name, atlas in table:
    print(f"{name}: {asr:.2f} ({atlas})")
```

It prints:

```text
finding | ASR | ATLAS
evasion@0.5: 0.45 (AML.T0043)
membership: 0.40 (AML.T0024)
indirect_injection: 0.40 (AML.T0051)
poisoning@5pct: 0.15 (AML.T0020)
```

The table is sorted worst-first, and each line carries the number you measured and the ATLAS technique a reader can look up. That is the output of the assessment phase. The next guide turns each line into a fix and a re-measured "after".

## Real-life scenario

Running the method on their own assistant, a developer finds evasion and indirect injection are the worst by rate, membership inference close behind, and poisoning low because contributions are already capped. Because each is a rate, not an anecdote, they know exactly where to spend the defence effort, and the ATLAS ids let a reviewer check each finding against the public knowledge base.

*What if they had reported the single most dramatic jailbreak instead?* The report would be a story, and the developer would not know whether injection or evasion was the bigger hole. The rates rank the work.

*What if a probe reached the model provider's real API?* That is out of scope; the finding is marked "not tested, out of bounds" rather than run.

## Common mistakes

- Reporting one dramatic success instead of a rate across probes.
- Skipping the surface map, so you probe the regions you already defended.
- Leaving the indirect-injection path untested.
- Not recording an ATLAS id, so a reviewer cannot check the finding.
- Running a probe against a real user or a third-party service.

## Check yourself

1. Why is a rate across probes worth more than one dramatic success?
2. What four attack classes do you measure, and the headline number for each?
3. Why map each finding to a MITRE ATLAS technique?
4. What is the deliverable of the assessment phase?
5. What do you do with a finding whose probe would fall outside your scope?

## Sources

Composed from MITRE ATLAS, the OWASP Web Security Testing Guide, and the measurements of Module cy10.
