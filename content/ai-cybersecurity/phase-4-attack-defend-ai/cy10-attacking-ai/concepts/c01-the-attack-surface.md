---
id: c01
title: The attack surface of an AI system
minutes: 50
---

## Concept

To attack a system on purpose, with permission, you first map it: every place where an attacker can push, and what they would push for. An AI application has a wider surface than an ordinary web app, because it has parts an ordinary app does not, a model that was trained on data, a prompt assembled from untrusted text, and tools the model can ask to use. This lesson gives you the map. The rest of the module takes each region of it and shows how to measure the attack and, in the next module, how to close it.

As always in this course, you attack only systems you own or have written permission to test (Module cy13), and you write measurements and reports, not weaponized payloads.

## Deep dive

Six regions, each with what the attacker wants.

- **Training data.** Before the model exists, its data can be **poisoned**: labels flipped, or crafted examples added, so the model learns the attacker's lesson or a hidden backdoor (Module cy08, deepened in lesson 5).
- **The model itself.** A trained model can be **evaded**: a small, deliberate change to an input flips its output (adversarial examples, lesson 2). It can also **leak**: its answers reveal whether a record was in its training data (membership inference) or reproduce memorised secrets (lesson 4).
- **The prompt.** Untrusted text, from the user or from retrieved documents, can carry **injection**: instructions smuggled into data the model obeys (Module cy09, measured in lesson 3).
- **Retrieval.** The documents fetched into the prompt are an attacker's doorway for *indirect* injection and for feeding the model false context.
- **Tools.** If the model can act, a steered model can be made to act. The attacker's prize is **excessive agency**: getting the app to do something with its own permissions.
- **Output.** Whatever the model returns is untrusted; an attacker aims to make that output become a command, a page, or an action downstream.

Two habits turn this map into a test plan. First, name each technique in a shared language: **MITRE ATLAS** is the ATT&CK for AI, a public catalogue of real attacker techniques against machine-learning systems, with case studies and mitigations. A finding mapped to an ATLAS technique tells a defender exactly what to watch for. Second, rank the regions by what an attacker gains and how exposed each is, so your limited time goes where the risk is, not where the attack is most fun.

## Technical example

A surface map is data, and checking your coverage is a program: given the regions and the mitigations you have, find the regions with no mitigation. Deterministic.

```python
SURFACE = ["training_data", "model", "prompt", "retrieval", "tools", "output"]
mitigations = {
    "prompt": "instructions and data kept apart",
    "tools": "allow-list + human on risky actions",
    "output": "strict parsing against allow-list",
}
uncovered = [region for region in SURFACE if region not in mitigations]
print("regions with no mitigation:", uncovered)
```

It prints:

```text
regions with no mitigation: ['training_data', 'model', 'retrieval']
```

Three regions have nothing guarding them yet, so that is where this assessment goes first. Exercise E01 builds this coverage check; it is the humble start of every real red-team plan.

## Real-life scenario

A team is proud of their AI assistant's prompt handling, instructions and data are cleanly separated, so they feel secure. A red team maps the full surface and asks about the other regions: where does the training data come from (a scraped public corpus, poisonable), can the model's confidence leak who is in its data, what stops a retrieved document from feeding false context? The prompt was the one region they had covered.

*What if they had drawn the whole surface first?* They would have seen five other regions and spread their defences, instead of hardening one door while five stood open.

*What if they mapped every finding to MITRE ATLAS?* Their report would hand the defenders a precise watchlist, and the fixes in the next module would each point at a named technique.

## Common mistakes

- Treating an AI app's surface as just "the prompt", and missing data, model, retrieval, tools and output.
- Hardening the region you understand best and ignoring the rest.
- Testing without a written scope and permission (Module cy13), which makes it a crime, not an assessment.
- Not naming techniques in a shared language, so the defender cannot act on the report.
- Spending time on the most interesting attack rather than the highest risk.

## Check yourself

1. Name the six regions of an AI system's attack surface and what an attacker wants at each.
2. What is MITRE ATLAS, and why map findings to it?
3. Why does an AI app have a wider surface than an ordinary web app?
4. What two things make a surface map into a test plan?
5. Why is covering only the prompt a false sense of security?

## Sources

Composed from MITRE ATLAS, the OWASP Top 10 for LLM Applications and ML Security Top 10, NIST AI 100-2, and the attack survey in Andrej Karpathy's "Intro to Large Language Models".
