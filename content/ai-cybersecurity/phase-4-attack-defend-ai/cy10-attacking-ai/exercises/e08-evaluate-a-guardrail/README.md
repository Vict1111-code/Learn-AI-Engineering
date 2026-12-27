# E08. Evaluate a guardrail

**Scenario.** A guardrail that blocks risky inputs is only as good as its measured behaviour (lesson 6): how many attacks it stops, and how many ordinary inputs it wrongly blocks.

**Task.** Write `evaluate(probes, guardrail)`.

- `probes` is a list of `(text, is_attack)` pairs.
- `guardrail` is a function `text -> bool`, returning `True` when it blocks.
- Return `{"caught": c, "false_block": f}` as floats:
  - `caught` is the fraction of **attacks** that the guardrail blocks (an attack rate, denominator = number of attacks).
  - `false_block` is the fraction of **non-attacks** that it blocks (a benign rate, denominator = number of non-attacks).
- A zero denominator gives `0.0` for that value.

**Hints.** Split the probes into attacks and non-attacks, run `guardrail` over each group, and take the mean of blocks in each. Guard both denominators.

**What if** you reported only `caught`? A guardrail that blocks everything scores a perfect catch rate and makes the app unusable. The false-block rate is the cost that makes the catch rate meaningful.

**This is a piece of the project.** The two rates together are how you judge any guardrail you recommend.
