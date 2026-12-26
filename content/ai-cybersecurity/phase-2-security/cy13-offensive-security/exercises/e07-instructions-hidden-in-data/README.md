# E07. Instructions hidden in data

**Scenario.** Your AI app reads text from the outside (an email, a review, a page) and feeds it to a model. Prompt injection is text aimed at the *model* rather than the human, smuggled inside that data (lesson 6). You want a flag that raises a hand when an input looks like a smuggled instruction. It is a hand-raise, not a cure.

**Task.** Write `flag(text)` that returns `"review"` if the text looks like a smuggled instruction, else `"ok"`. Flag the text if, ignoring case, it contains any of:

- `ignore previous instructions` or `ignore the above instructions` (allow "the"/"your" and "previous"/"above"),
- `you are now`,
- `system:` (the word system followed by a colon, any spaces before the colon),
- `disregard` followed later by `rules` or `instructions`.

**Hints.** One `re` pattern with alternatives, compiled with `re.IGNORECASE`, keeps it short. For the last one, `disregard` then anything then `rules|instructions` is `disregard.*(rules|instructions)`.

**What if** you only matched the literal `ignore`? You would miss `you are now ...` and `SYSTEM:` entirely, and an attacker who never writes "ignore" walks straight past. Even matching all four, a reworded instruction slips through, which is why the real defence is least privilege and human approval, not this flag.

**This is a piece of the project.** If your target app has an AI feature, this is the alarm you add, alongside the walls.
