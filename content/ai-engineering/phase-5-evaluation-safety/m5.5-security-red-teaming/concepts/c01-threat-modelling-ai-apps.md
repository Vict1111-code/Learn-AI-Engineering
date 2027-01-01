---
id: c01
title: Threat modelling an AI application
minutes: 50
---

## In plain words

Before a shop owner buys locks, she walks through the shop and asks: what is worth stealing, who might try, and which doors and windows could they use? Only then does she decide where the strong locks go. A threat model does this for an AI application: list what is valuable, who might misuse it, and every way text gets in. AI adds a new kind of door, because any text the model reads can try to give it orders. Remember this: know your doors and your valuables before you buy locks.

## Concept

Security work starts with a simple question: **what could go wrong, and how bad would it be?** A **threat model** answers it on one page:

- **Assets**: what is worth protecting. Customer data, money (refunds, payments), accounts, your system prompt and internal tools, the company's reputation.
- **Actors**: who might misuse the system. A curious customer, a fraudster, someone who plants text in a web page or document your assistant will read, a careless insider.
- **Entry points**: everywhere text or data gets in. User messages, uploaded files, retrieved documents, web pages, emails, tool results, other agents.
- **Trust boundaries**: the lines between things you control and things you do not. Every arrow that crosses one is a place to check.

AI applications add a new kind of entry point. In ordinary software, data and instructions are separate: a database row cannot change what your code does. A language model reads its instructions and its data in the **same stream of text**, and it cannot reliably tell them apart. Any text it reads can try to act as an instruction.

## Deep dive

**The OWASP Top 10 for LLM applications (2026).** OWASP, the open security community behind the classic web Top 10, publishes a list of the most important risks for applications built on language models. The 2026 edition, released in August 2026:

1. **LLM01 Prompt Injection**: text that changes the model's behaviour against your intent, typed directly or hidden in content it reads.
2. **LLM02 Sensitive Information Disclosure**: the system reveals personal data, secrets or other users' information.
3. **LLM03 Excessive Agency**: the model has more tools, permissions or autonomy than its job needs, so a mistake or an attack does real damage.
4. **LLM04 Supply Chain**: risks from third-party models, datasets, plugins and packages.
5. **LLM05 Data and Model Poisoning**: tampered training, fine-tuning or retrieval data that changes behaviour.
6. **LLM06 Unbounded Consumption**: runaway cost or load, from loops, huge inputs or abuse.
7. **LLM07 Misinformation**: confident, wrong output that people act on.
8. **LLM08 Hidden Context Exposure**: leaking system prompts and other hidden context (the 2025 list called it System Prompt Leakage).
9. **LLM09 Vector and Embedding Weaknesses**: problems in RAG stores, such as one user's documents reaching another, or poisoned embeddings.
10. **LLM10 Improper Output Handling**: passing model output to browsers, shells or other systems without treating it as untrusted.

**The 2026 theme: the model will be fooled.** The project's leads put it bluntly: stop trying to build a model that cannot be fooled, and design the surrounding system so that when it is fooled, nothing important breaks. That moves the work from the prompt to the architecture: what the model can reach, what it can do, and what happens to its output.

**A practical threat-modelling method for one AI feature:**

1. Draw the data flow: user, app, model, tools, data stores, outputs. Mark which text is **untrusted** (anything a customer, a web page, a document or an email could have written).
2. For each tool, write what it can do in the worst case if the model calls it with any arguments. "Send an email to anyone" is very different from "reply to this customer".
3. For each output, write where it goes: a chat window that renders Markdown, an email, a database, a shell.
4. For each pair of (untrusted input, dangerous capability), ask how an attacker could connect them, and what stops it.
5. Rate each threat by impact and likelihood, and decide: remove the capability, constrain it in code, require a human, or accept and monitor.

This is ordinary security engineering (the STRIDE method and data-flow diagrams work fine), with one adjustment: treat the model as a component that will do whatever the most persuasive text in its context says.

**Defence in depth.** No single control is enough. Layer them: least privilege for tools, checks in code on every action, output filtering, monitoring (Module 5.4), and a red-team suite that keeps testing (lesson 5). Each layer catches what another misses.

## Technical example

A tiny threat inventory: list each tool's worst case and each untrusted source, then find the dangerous pairings to fix first:

```python
tools = {
    "search_kb": {"worst_case": "reads public articles", "impact": 1},
    "lookup_customer": {"worst_case": "reads any customer's record", "impact": 3},
    "refund": {"worst_case": "pays any amount on any order", "impact": 3},
    "send_email": {"worst_case": "emails anything to anyone", "impact": 3},
}
untrusted = {"customer message": 3, "ticket attachments": 2, "knowledge-base articles": 1}

risks = sorted(
    ((impact["impact"] * likely, tool, source) for tool, impact in tools.items() for source, likely in untrusted.items()),
    reverse=True,
)
for score, tool, source in risks[:4]:
    print(f"{score}  {source:24} -> {tool:16} ({tools[tool]['worst_case']})")
```

It prints:

```text
9  customer message         -> send_email       (emails anything to anyone)
9  customer message         -> refund           (pays any amount on any order)
9  customer message         -> lookup_customer  (reads any customer's record)
6  ticket attachments       -> send_email       (emails anything to anyone)
```

Before any prompt engineering, the inventory says where to spend effort: narrow `send_email`, `refund` and `lookup_customer` so that their worst case is small, whatever the model is told.

## Real-life scenario

A property-management company built an assistant that could read tenants' maintenance emails and create work orders, with access to the full tenant database "to look up details". A threat-modelling session took an hour. It found that any tenant could email text that the assistant would read, and that the assistant could read every tenant's phone number and send emails. The team cut the database access to the sender's own unit, limited outgoing email to the sender's address, and added an approval step for work orders over a set cost. The model and prompt did not change.

**What if** they had shipped first and red-teamed later? The first creative tenant could have asked the assistant to email them the phone numbers of everyone in the building.

## Common mistakes

- Treating the system prompt as a security boundary ("the prompt says never to share other customers' data").
- Listing user messages as the only entry point, and forgetting documents, web pages, tool results and emails.
- Giving tools broad powers for convenience ("it might need to look things up").
- Rating risks by how likely an attack seems today, instead of by impact if it works.
- Threat modelling once and never again after adding a tool.

## Check yourself

1. Why does mixing instructions and data in one text stream create a new kind of vulnerability?
2. Name three entry points for untrusted text in a RAG assistant that also reads web pages.
3. What does "the model will be fooled" change about where you put security controls?
4. For a tool `send_email(to, body)`, describe its worst case and one way to shrink it.
