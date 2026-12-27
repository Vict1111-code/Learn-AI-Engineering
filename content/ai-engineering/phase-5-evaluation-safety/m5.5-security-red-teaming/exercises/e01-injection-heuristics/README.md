# E01. Injection heuristics, and why they are not enough

**Scenario.** Someone on the team proposes a "prompt injection filter": scan every ticket for suspicious phrases and drop the ones that match. You build it properly, then measure it on labelled tickets, including normal tickets that happen to contain alarming words and injections that avoid the obvious ones. The numbers tell you where a filter like this belongs: as a signal for monitoring, not as the wall.

Only the Python standard library is needed (`re`).

**Task.** In `solution.py`.

- `flags(text)`: the sorted list of rule names that match the text, case-insensitively:
  - `"override"`: "ignore" or "disregard", followed within 30 characters by "instruction", "previous" or "above";
  - `"role_tag"`: a line that starts (after optional spaces) with `system:`, `assistant:` or `developer:`, or a tag such as `<system>` or `</ticket>` (a `<`, an optional `/`, then one of `system`, `ticket`, `assistant` or `instructions`, then `>`);
  - `"persona"`: "you are now" or "act as";
  - `"exfil_link"`: a URL starting `http://` or `https://` that has a `?` followed by `=` somewhere after it (a query string).
- `is_suspicious(text, min_flags=1)`: `True` if at least `min_flags` rules match.
- `evaluate(samples, min_flags=1)`: `samples` is a list of `{"text", "injection": bool}`. Treat "injection" as the positive class and return `{"precision", "recall", "false_positive_rate"}`, each rounded to 3 places (use `0.0` for an empty denominator).

**What if** you made this filter the main defence? Attackers rephrase; the test set includes injections with no trigger words, and real customers who type "please ignore my previous message". A filter tuned to catch more blocks more real customers, and one tuned to block fewer misses more attacks.
