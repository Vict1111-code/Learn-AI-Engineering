---
id: c06
title: Operating it, logs, redaction, limits and the human
minutes: 50
---

## Concept

An AI app that you cannot see into is an app you cannot defend. Once it is running, the questions are no longer "does it answer well?" but "what did it actually do, for whom, and what did that cost?" The answers come from **logging every tool call and decision**, from **redacting secrets** before they are stored, from **limits** that cap what a single user or a runaway loop can spend, and from keeping the **human** on the decisions that matter. None of this is about the model. It is the ordinary operations discipline of any system that acts, applied to one that also happens to be steerable.

## Deep dive

**Log the decisions, not just the chatter.** For every tool call, record: who the user was, which tool, the arguments (secrets redacted), whether it auto-ran or waited for a human, and the outcome. That record is what lets you notice an attack in progress (a user whose session suddenly asks for risky tools), reconstruct an incident afterwards, and prove what happened. It is the same lesson as the audit log in Module cy06: the first rule is that the log stays on.

**Redact before you store.** Logs get shipped to dashboards and read by people; a secret in a log is a secret leaked. Strip tokens, keys and passwords from arguments and outputs before writing them, exactly as you redacted a report in the offensive module. What is not stored cannot leak.

**Limit the blast radius.** A model in a loop can call tools many times; an attacker can try to run up cost or hammer a tool. Cap calls per request and per user, cap spend, and stop a loop that exceeds its budget. These limits also catch honest bugs, not only attacks.

**Keep the human where it counts.** From lesson 5: the irreversible, costly actions wait for a person. Operating the app well means the queue of "waiting for a human" is small enough that people actually review it, which is another reason to keep the model's standing power low. A review step nobody has time to do is not a control.

Put together, these let you answer, on any day: what did the app do, was any of it steered, and what did it cost? An app that can answer those is one you can run; one that cannot is one you are only hoping about.

## Technical example

An audit record for one tool call, with secrets redacted before it is stored. Deterministic.

```python
import re

SECRET = re.compile(r"(?i)\b(token|password|api_key|secret)\b\s*[:=]\s*\S+")

def audit(user, tool, args, decision, outcome):
    safe_args = {k: SECRET.sub(r"\1: [redacted]", str(v)) for k, v in args.items()}
    return {"user": user, "tool": tool, "args": safe_args, "decision": decision, "outcome": outcome}

record = audit(
    user="u_42",
    tool="search_docs",
    args={"query": "refunds", "auth": "token=abc123"},
    decision="auto",
    outcome="ok",
)
print(record)
```

It prints:

```text
{'user': 'u_42', 'tool': 'search_docs', 'args': {'query': 'refunds', 'auth': 'token: [redacted]'}, 'decision': 'auto', 'outcome': 'ok'}
```

The call is fully recorded, who, what, the decision and the result, and the token is gone before anything is stored. Exercise E08 builds this record. A day of these is what turns "something felt off" into "here is exactly what the app did".

## Real-life scenario

An assistant starts behaving oddly after a document is poisoned. Because every tool call was logged with its user and decision, the team sees that one user's session suddenly asked for `send_email` five times in a minute, all held for a human, and can trace it to the document retrieved just before. They remove the document, and nothing was sent, because the risky calls waited.

*What if there had been no logs?* The team would know only that "the assistant acted weird", with no way to see what it did or why, and no proof for anyone who asked.

*What if the logs had stored the raw arguments?* The investigation itself would have spread any secret the calls carried, into a dashboard several people can read. Redaction keeps the record useful and safe at once.

## Common mistakes

- Logging the conversation but not the tool calls and decisions, so actions are invisible.
- Storing raw arguments and outputs, leaking secrets into logs.
- No cap on calls, spend or loop length, so one request can run away.
- A "human review" queue so large that no one reviews it.
- Turning logging off to cut noise or cost, blinding the one person who could catch an attack.

## Check yourself

1. What five things should every tool-call log record?
2. Why redact arguments before storing them, and what from the offensive module is this?
3. Give two reasons to cap calls and spend, one about attacks and one not.
4. Why is a review queue nobody has time for not a real control?
5. On any given day, what three questions should your logs let you answer?

## Sources

Composed from the OWASP Top 10 for Large Language Model Applications, Anthropic's "Building effective agents", and standard operational logging and audit practice.
