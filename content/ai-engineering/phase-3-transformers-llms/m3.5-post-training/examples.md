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

## Example 6. How much of a chat does the model learn from?

A chat of two turns, one token per byte as in E01. Then the same batch averaged two ways, as in E05.

```python
chat = [("user", "Is ₦5,000 enough for the trip?"), ("assistant", "For two days, yes."),
        ("user", "And for a week?"), ("assistant", "No. Plan for about ₦15,000.")]
ids, counts = [], []
for role, text in chat:
    body = list(text.encode("utf-8")) + ["<|end|>"]
    ids += ["<|" + role + "|>"] + body
    counts += [False] + [role == "assistant"] * len(body)
print(f"{len(ids)} tokens, {sum(counts)} count for the loss ({sum(counts) / len(ids):.0%})")

short = [0.9] * 10                     # invented losses: ten answers of 10 tokens
long_ = [0.3] * 900                    # and one explanation of 900 tokens
tokens = short * 10 + long_
print(f"mean over tokens:   {sum(tokens) / len(tokens):.3f}")
print(f"mean over examples: {(sum(0.9 for _ in range(10)) + 0.3) / 11:.3f}")
```

It prints:

```text
102 tokens, 49 count for the loss (48%)
mean over tokens:   0.360
mean over examples: 0.845
```

Less than half of the tokens teach anything, and that is normal: the questions are there so that the model can read them, not write them. The two means tell very different stories about the same batch. The mean over tokens is dominated by the one long explanation, which is already learned well (0.3), and hides that the ten short answers are still poor (0.9).

**Scenario.** Your loss curve looks fine, but users say the short answers are clumsy. *What if* you switch to the mean over examples? Each short answer gets as much say as the long one, and their loss becomes visible. Check both numbers before you change the training.

## Example 7. A reward model in ten lines

Six invented comparisons. Each answer has one feature, its helpfulness. The Bradley-Terry model says: the chance that answer a beats answer b is `sigmoid(r_a − r_b)`.

```python
import numpy as np

# Invented: 6 comparisons. Each answer has one feature, its helpfulness from 0 to 1.
good = np.array([[0.9], [0.7], [0.8], [0.4], [0.6], [0.3]])
bad = np.array([[0.2], [0.5], [0.1], [0.5], [0.2], [0.1]])
w = np.zeros(1)
for _ in range(2000):
    p = 1 / (1 + np.exp(-(good - bad) @ w))        # chance that "good" wins
    w -= 0.5 * (-(1 - p) @ (good - bad) / len(good))
print(f"w = {w[0]:.2f}")
for a, b in [(0.9, 0.2), (0.6, 0.5), (0.4, 0.5)]:
    print(f"helpfulness {a} against {b}: P(first wins) = {1 / (1 + np.exp(-w[0] * (a - b))):.2f}")
```

It prints:

```text
w = 8.77
helpfulness 0.9 against 0.2: P(first wins) = 1.00
helpfulness 0.6 against 0.5: P(first wins) = 0.71
helpfulness 0.4 against 0.5: P(first wins) = 0.29
```

One pair is "wrong" (the less helpful answer won), as real labels often are. That is why the weight stays finite, and why a close call (0.6 against 0.5) gets only 71 %, not 100 %. The reward model has learned a *scale*: how much a step in helpfulness is worth.

**Scenario.** You add a second feature, length, and the raters liked long answers a little. *What if* you then pick the best of 64 answers by this reward? The winners are long, and not always helpful: reward hacking, as in E03.

## Example 8. One question, four answers, four advantages

A checker as in E04 (shortened here), and the group baseline that GRPO uses: each answer is compared with the other answers to the same question.

```python
import re
import statistics


def reward(text, truth):
    boxes = re.findall(r"\\boxed\{([^{}]*)\}", text)
    if "<think>" not in text or "</think>" not in text or len(boxes) != 1:
        return 0.0
    return 1.0 if boxes[0].strip() == str(truth) else 0.1


group = ["<think>36 - 5</think> \\boxed{31}",
         "<think>36 + 5</think> \\boxed{41}",
         "The answer is \\boxed{31}",
         "<think>3 * 12 - 5</think> \\boxed{31}"]
rewards = [reward(t, 31) for t in group]
mean, std = statistics.mean(rewards), statistics.pstdev(rewards)
print("rewards:   ", rewards)
print("advantages:", [round((r - mean) / (std + 1e-6), 2) for r in rewards])
```

It prints:

```text
rewards:    [1.0, 0.1, 0.0, 1.0]
advantages: [1.0, -0.89, -1.1, 1.0]
```

The two right answers are pushed up, the wrong one is pushed down, and the one without thinking is pushed down most, although its number is right. The format rule is part of the reward, so the model learns it too.

**Scenario.** All four answers to a hard question are wrong and well formed: rewards 0.1, 0.1, 0.1, 0.1. *What if* you train on it? The advantages are all 0, and the question teaches nothing. Questions that the model solves sometimes, not never and not always, are where the learning happens.
