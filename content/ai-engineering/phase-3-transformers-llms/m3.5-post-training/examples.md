# Worked examples: Post-training

## Example 1. Which tokens count?

```
<|user|>Is ₦5,000 enough?<|end|><|assistant|>For two days, yes.<|end|>
```

Only `For two days, yes.<|end|>` counts. **Scenario.** *What if `<|end|>` did not count?* The model never learns to stop. In use, it writes on and on, and finally starts a new `<|user|>` turn itself.

## Example 2. Three methods, three kinds of data

| Method | Data you need | What it changes |
|---|---|---|
| SFT | good examples | form, style, the kind of answer |
| reward model + RL, or DPO | pairs: better and worse | which of the answers the model can already write it prefers |
| rewards from a checker | questions with checkable answers | how often a solvable problem is solved |

**Scenario.** You have 300 customer chats and no time for labelling. *Which method?* SFT. Pairs and checkers come later, when you know what goes wrong.

## Example 3. Reading the DPO numbers

```python
import math

beta, chosen, rejected = 0.1, 2.0, -6.0   # changes of log-probability against the reference
h = beta * (chosen - rejected)
print(f"margin {h:.1f}, loss {math.log1p(math.exp(-h)):.3f}")
```

It prints:

```text
margin 0.8, loss 0.371
```

**Scenario.** The loss falls nicely. *Is the model better?* Look at the rejected side: −6 means it now finds that answer about 400 times less likely. If both numbers go down, the model is unlearning the good answer too, only more slowly.

## Example 4. Is this checker fair?

| Answer | Truth | Should it count? |
|---|---|---|
| `\boxed{1/2}` | 0.5 | yes |
| `\boxed{0.5 or 1}` | 0.5 | no |
| `\boxed{1,000}` | 1000 | yes |
| `the answer is 0.5` | 0.5 | no, if the format was required |

## Example 5. pass@1 or pass@8?

8 answers per question, 2 right on average. pass@1 is 25%, pass@8 is much higher. **Scenario.** *Is the model good at the task?* It is often able to, but unreliable. That is exactly the situation in which training with a checker helps most.
