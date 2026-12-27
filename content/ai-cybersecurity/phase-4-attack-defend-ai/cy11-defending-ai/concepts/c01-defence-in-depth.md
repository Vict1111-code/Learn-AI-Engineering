---
id: c01
title: Defence in depth, a control at every point
minutes: 55
---

## Concept

Module cy10 ended with a map: the regions of an AI app an attacker targets, and which ones had no control. Defence begins by filling that map. The principle is **defence in depth**: no single control is a wall, so you place a control at every point of the surface, and you accept that each one leaks. An attacker who gets past the input filter still meets the least-privilege tool; one who gets past that still meets the human gate. The job this module opens is to lay a control over every region and then **measure the coverage** you achieved, the same coverage check from cy10, now run against your defences instead of your gaps.

## Deep dive

The surface from cy10 has six regions, and each takes a different kind of control.

- **Training data.** Provenance and integrity checks (lesson 4): know where every example came from, limit any one contributor's influence, scan for poison.
- **Model.** Hardening against evasion (lesson 2) and shrinking the privacy gap (lesson 3): bound inputs, detect out-of-distribution ones, regularise, don't expose raw confidence.
- **Prompt.** Separation of instructions from data (Module cy09): the model never treats retrieved or user text as instructions.
- **Retrieval.** Treat every retrieved document as untrusted (cy09), and scan it on the indirect-injection path (lesson 2).
- **Tools.** Least privilege: an allow-list, a schema, scopes, a human gate on risky actions (cy09).
- **Output.** Validate and parse the model's output as a stranger (cy09), and log it (lesson 5).

Two ideas hold the map together. **Layering**: because each control leaks, you want several in the path of any one attack, so the attacker must defeat all of them. **Coverage**: a region with no control is where the attacker starts, so you measure how many regions are covered and drive the uncovered count to zero. The honest report is not "we are secure" but "every region has a control, here is the residual risk at each" (the number each later lesson produces). You map each control to a **MITRE ATLAS mitigation**, so a defender can see exactly which technique it blunts.

Defence in depth also means graceful failure: when a control fires, the app should fail closed (refuse, queue for a human) rather than open (do the risky thing anyway). A control that fails open is decoration.

## Technical example

Run the coverage check from the defender's side: which regions now have a control, and which are still open. Deterministic.

```python
SURFACE = ["training_data", "model", "prompt", "retrieval", "tools", "output"]
controls = {
    "prompt": "instruction/data separation",
    "tools": "allow-list + schema + human gate",
    "output": "strict parsing + logging",
    "model": "input bounds + OOD detector",
}
covered = [r for r in SURFACE if r in controls]
uncovered = [r for r in SURFACE if r not in controls]
print(f"covered {len(covered)} of {len(SURFACE)}: {covered}")
print(f"still open: {uncovered}")
```

It prints:

```text
covered 4 of 6: ['model', 'prompt', 'tools', 'output']
still open: ['training_data', 'retrieval']
```

Four regions have a control and two, training data and retrieval, are still open, exactly the attacker's starting points. The report lists regions in `SURFACE` order, not dict order, so you read coverage the same way whatever the controls. Exercise E01 builds this check, and the rest of the module fills the open regions.

## Real-life scenario

A team adds one strong input filter and calls the app secure. A red team walks straight in through retrieval, a region with no control at all. The filter was a wall across one door in a building with six.

*What if the team had mapped coverage first?* They would have seen four doors unguarded and spent their effort on the open ones, not a second lock on the one already covered.

*What if a control failed open?* An attacker who tripped it would get the risky action anyway. Failing closed is what makes a control count.

## Common mistakes

- One strong control and five open regions, called "secure".
- A control that fails open, so tripping it changes nothing.
- No coverage measurement, so no one knows which regions are open.
- Not mapping controls to a named mitigation, so a defender cannot tell what each blunts.
- Treating defence as a wall instead of layers, so one bypass ends the game.

## Check yourself

1. What does defence in depth assume about every single control?
2. Why measure coverage of the surface rather than the strength of one control?
3. What does it mean for a control to fail closed, and why does it matter?
4. Name the control that belongs at the tools region and at the prompt region.
5. Why map each control to a MITRE ATLAS mitigation?

## Sources

Composed from MITRE ATLAS mitigations, the Google Secure AI Framework (SAIF), the NIST AI Risk Management Framework, and the surface map of Module cy10.
