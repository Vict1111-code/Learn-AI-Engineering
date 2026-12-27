# E03. The layered gate

**Scenario.** Injection defence is layered (lesson 3): a detector flags attempts, least-privilege tools limit the damage, and a human gate stands in front of risky actions. The decision that ties them together: refuse, send to a human, or run automatically.

**Task.** Write `decide(action, injection_flagged, risky)`.

- `injection_flagged` is `True` if the detector flagged the input.
- `risky` is a set of action names that need a human.
- Return `"refuse"` if `injection_flagged` is true; otherwise `"human"` if `action` is in `risky`; otherwise `"auto"`.

**Hints.** Check `injection_flagged` first, then `action in risky`, then fall through to `"auto"`. Order matters: a flagged input is refused even if the action looks safe.

**What if** you checked `risky` before the injection flag? A flagged input requesting a safe-looking action would run automatically. The alarm has to win.

**This is a piece of the project.** This gate is where your injection layers meet.
