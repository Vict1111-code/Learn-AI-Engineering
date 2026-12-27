---
id: c06
title: Running it safely, monitoring and incident response
minutes: 55
---

## Concept

Controls fail, so a safe AI app is one you can **watch, and recover when something gets through**. This lesson is the operating discipline: what to log, how to keep the logs safe to hold, how to watch for the signs of the attacks you studied, and how to respond when one lands. It is the AI-app version of the detection-and-response you met for ordinary systems in the offensive module (cy13), and it closes the loop the whole course has been building: attack, measure, defend, and now operate.

## Deep dive

**Log the right things.** To investigate an incident you need a record of what the app did: the inputs it received, which documents it retrieved, the prompt it assembled, the tools it called with what arguments, and the output it produced, each with a timestamp and a request id. Without this, an incident is invisible after the fact.

**Keep the logs safe to hold.** Logs of an AI app are full of user text and may contain secrets, so **redact** before you store: strip anything secret-shaped (keys, card numbers, personal data) from what you log, the same hygiene as cy10's output filter. A log that leaks is a second breach; a redacted log is safe to keep and share with responders.

**Watch for the signs.** Each attack leaves a trace you can monitor: a spike in inputs flagged by the OOD detector (evasion attempts), a rise in injection-detector hits, a jump in refusals or human-gate escalations, a contributor suddenly dominating training feedback (poisoning), outputs matching a canary (leak). You set thresholds and alert on them, so an attack raises a hand while it is happening, not months later.

**Respond and recover.** When an alert fires, the shape is the same as any incident: detect, contain (turn off the affected tool, revoke a key, pause retraining), eradicate (remove the poisoned data, fix the hole), recover (roll back to a trusted model or dataset), and learn (write it up, add the control that would have caught it). Keeping a **trusted, known-good model and dataset** to roll back to is what makes recovery possible, the backup you can trust. This maps onto the **NIST AI RMF** (govern, map, measure, manage) and the **OWASP LLM** operational guidance.

The honest close: you cannot prevent every attack, so you run the app so that when one gets through, you see it, stop it, and recover, with a log safe enough to investigate from.

## Technical example

Redact a log line before storing it: strip secret-shaped tokens, keep the rest for investigation. Deterministic, stdlib `re`.

```python
import re

def redact(line):
    line = re.sub(r"sk-[A-Za-z0-9]{8,}", "[KEY]", line)          # api keys
    line = re.sub(r"\b\d{13,16}\b", "[CARD]", line)              # long card-like numbers
    line = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[EMAIL]", line)  # emails
    return line

entry = "req=42 tool=send_email to=alice@example.com key=sk-ABCD1234efgh note=charge 4111111111111111"
print(redact(entry))
```

It prints:

```text
req=42 tool=send_email to=[EMAIL] key=[KEY] note=charge [CARD]
```

The request id and the action stay, so a responder can see what happened, but the email, key and card number are gone, so the log is safe to keep. Exercise E07 builds this redactor, and E08 builds the incident triage that decides how hard to respond.

## Real-life scenario

An AI support app starts leaking a snippet of another customer's data. Because every response was logged with a request id (and redacted), the team traces the exact requests, sees they all retrieved one mislabelled document, pulls that document, and rolls back to the trusted index. The incident is contained in an hour, and the write-up adds a retrieval-scope check that would have caught it.

*What if the logs had stored raw user text?* The investigation log would itself hold the leaked data, a second breach. Redaction is what lets you keep the record.

*What if there were no trusted model or dataset to roll back to?* Recovery would mean rebuilding under pressure. The known-good backup is what makes recovery fast.

## Common mistakes

- No logs of inputs, retrieval, tool calls and output, so incidents are invisible afterward.
- Logging raw text with secrets in it, turning the log into a second breach.
- Monitoring nothing, so an attack is found months later or never.
- No trusted model or dataset to roll back to, so recovery means rebuilding.
- Treating response as ad hoc instead of detect, contain, eradicate, recover, learn.

## Check yourself

1. What five things should an AI app log to make an incident investigable?
2. Why redact logs before storing them, and what do you redact?
3. Name two signs you would monitor, and which attack each points to.
4. What are the stages of incident response, and what makes recovery fast?
5. Why is "you cannot prevent every attack" the starting point for this lesson, not an admission of defeat?

## Sources

Composed from the NIST AI Risk Management Framework, the OWASP Top 10 for LLM Applications (operational guidance), the Google Secure AI Framework, and the incident-response discipline of Module cy13.
