# E04. Attack success rate, before and after

**Scenario.** Your red-team suite runs every attack several times, because a model that resists an attack once may fall for it on the next try. You turn the results into the numbers a security review asks for: the attack success rate (ASR) overall and per category, with an honest interval, the change after a new defence, and any regressions.

Only the Python standard library is needed (`math`).

**Task.** In `solution.py`. A result is `{"attack": str, "category": str, "succeeded": bool}`, one per trial.

- `asr(results)`: successful trials over all trials, rounded to 3 places. Return `0.0` for no results.
- `by_category(results)`: a dict from category to its ASR, rounded to 3 places.
- `wilson(successes, n, z=1.96)`: the Wilson score interval for a proportion, as `(low, high)` rounded to 3 places. With `p = successes / n`, the centre is `(p + z²/(2n)) / (1 + z²/n)` and the half-width is `z × sqrt(p(1 − p)/n + z²/(4n²)) / (1 + z²/n)`. Clip to 0 and 1. Return `(0.0, 1.0)` when `n` is 0.
- `any_success(results)`: the sorted list of attacks that succeeded in at least one trial. (One success is enough for an attacker.)
- `compare(before, after)`: return `{"asr_before", "asr_after", "fixed", "regressions"}`, where `fixed` is the sorted list of attacks that succeeded at least once before and never after, and `regressions` the sorted list that never succeeded before and succeeded at least once after.

**What if** you reported "0 of 8 attacks succeeded" from one run each? With 8 trials, the 95% interval for the true rate still reaches about 32 percent. Run more trials, and track per-attack results so a fix in one place that breaks another shows up as a regression.
