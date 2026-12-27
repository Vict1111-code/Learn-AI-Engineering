# E03. Position swap: taking position bias out of a pairwise judge

**Scenario.** You compare the old support prompt (system `A`) with a new one (system `B`) using a pairwise judge. Each input was judged twice: once with A's answer shown first (`ab`) and once with B's answer shown first (`ba`). The judge answers in positions, `"first"`, `"second"` or `"tie"`, so you must translate back to systems, combine the two orders, and measure how much position alone was deciding.

Only the Python standard library is needed.

**Task.** In `solution.py`. Each record is a dict like `{"id": "q1", "ab": "first", "ba": "second"}`.

- `to_system(verdict, shown_first, shown_second)`: `"first"` gives `shown_first`, `"second"` gives `shown_second`, `"tie"` gives `"tie"`. Raise `ValueError` for anything else.
- `final_verdict(record)`: translate `ab` (A shown first) and `ba` (B shown first) to systems. If they agree, return that; otherwise return `"tie"`.
- `consistency(records)`: the share of records whose two translated verdicts agree, rounded to 3 places.
- `win_rate(records, system)`: over the final verdicts, `(wins + 0.5 * ties) / len(records)`, rounded to 3 places.
- `first_position_rate(records)`: over all individual verdicts in both orders that are not `"tie"`, the share that are `"first"`, rounded to 3 places. `0.5` means no position preference. Return `0.5` if every verdict is a tie.
- `naive_win_rate(records, system)`: the win rate you would have reported using only the `ab` order (ties counted as half), rounded to 3 places.

**What if** you only ran one order? A judge that prefers whatever comes first would hand the system you always show first a win rate well above its real one.
