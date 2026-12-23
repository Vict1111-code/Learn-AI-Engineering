# E04. Rewards that can be checked
**Scenario.** For maths and code there is a better judge than a person or a reward model: the answer is right or wrong, and a program can check it. Reasoning models are trained this way. The model writes its thinking and an answer, a checker gives 1 or 0, and the model is pushed towards the answers that scored. The checker is now the most important piece of code in the training, because the model will find every hole in it.

Only the Python standard library is needed.

**The format.** The model must write its thinking between `<think>` and `</think>`, and then the final answer as `\boxed{...}`:

```
<think>3 bags of 12 is 36, minus 5 sold.</think> The farmer has \boxed{31} bags.
```

**Task.**

- `extract_answer(text)`: the content of the **last** `\boxed{...}`, with nested braces handled (`\boxed{\frac{1}{2}}` gives `\frac{1}{2}`), stripped of spaces at the ends. `None` if there is none, if it is empty, or if its braces are not closed.
- `to_number(s)`: turns `"31"`, `" 1,250 "`, `"-0.5"`, `"3/4"`, `"\frac{3}{4}"` and `"$12"` into a `Fraction`. `None` if it is not a number. Use `fractions.Fraction`, so that `0.1 + 0.2` problems cannot happen.
- `correct(text, truth)`: `True` if the extracted answer equals `truth`: as numbers if both are numbers, otherwise as strings after removing spaces and lowercasing.
- `well_formed(text)`: exactly one `<think>` followed later by exactly one `</think>`, with no `\boxed` inside the thinking, and exactly one `\boxed{...}` after it.
- `reward(text, truth)`: 1.0 if well formed and correct, 0.1 if well formed but wrong, and 0.0 otherwise.
- `group_advantages(rewards, eps=1e-6)`: the rewards of several answers to the **same** question. Returns `(r − mean) / (std + eps)`, with the standard deviation over the group. If all are equal, all advantages are 0: the question teaches nothing.
- `pass_at_k(n, c, k)`: `n` answers, `c` of them right. The chance that at least one of `k` answers, drawn without putting back, is right: `1 − C(n−c, k) / C(n, k)`. Use `math.comb`.

**What if** `correct` accepted any answer that *contains* the right number? Then `\boxed{31 or 32 or 33}` would score, and the model would learn to list numbers. Every loose rule in a checker becomes a habit of the model.
