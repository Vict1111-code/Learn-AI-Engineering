---
id: c04
title: "Reasoning models and rewards that can be checked"
minutes: 60
---

## In plain words

A maths teacher at a secondary school does not need to like an answer: the teacher checks it against the answer key, and it is right or wrong. If the key is strict, pupils learn to solve the problems. If the key accepts "31 or 32 or 33", pupils learn to write lists. Models trained with rewards from a program are those pupils, and they are very good at finding a loose key. Remember: when a program gives the reward, the program must be strict, because every hole in it becomes a habit of the model.

## Concept

For many tasks, the best judge is not a person: the answer to a maths problem is right or wrong, and a program passes its tests or it does not. If a program can check the answer, you can train without people and without a reward model. The model writes a solution, the checker gives 1 or 0, and the training pushes the model towards what scored. When the model is allowed to write its thinking before the answer, it learns to think longer, check its own work and try again. These are the **reasoning models**.

## Deep dive

**Rewards from rules.** The DeepSeek-R1 report describes a model trained this way, without any supervised examples first, with two kinds of rule-based reward: one for the correctness of the answer and one for the format, so that the answer can be found by a program, for example inside a box. For code, test cases play the same role.

**GRPO: the group is the baseline.** RL needs to know whether a result was *better than expected*. PPO trains a second network for this. GRPO, introduced in the DeepSeekMath paper, does without it: for each question it writes a whole group of answers, and the average reward of the group is the baseline. An answer above the average is pushed up, one below it down. Divided by the spread of the group, this is the **advantage**, which you calculate in E04.

**A question that teaches nothing.** If all 8 answers are wrong, all advantages are 0. If all are right, also 0. Only questions that the model solves *sometimes* teach it something. So teams choose their training questions by difficulty: neither too easy nor too hard for the current model.

**pass@k.** Write `n` answers, count `c` correct ones. pass@k is the chance that at least one of `k` answers is right. The paper that introduced it for code shows that the obvious formula `1 − (1 − c/n)^k` underestimates it, and gives an unbiased one: `1 − C(n−c, k) / C(n, k)`. pass@1 is the everyday quality. pass@10 says what the model *could* do, and so how much RL may still bring out of it.

**Thinking costs tokens.** A reasoning model writes hundreds or thousands of tokens before the answer. That improves the result on hard problems, and costs time and money on every question. For "what is the capital of Kenya", it is waste.

**The checker becomes the teacher.** Whatever the checker accepts, the model will learn. If it accepts "31 or 32", the model learns to list. If it compares strings exactly, "31.0" is wrong, and the model learns a format instead of maths. Write the checker as carefully as a test suite, and try to cheat it yourself before the model does.

**Where it does not work.** An essay, a summary, advice: there is no checker. There, reward models and preferences remain.

## Technical example

A loose and a strict checker on six answers to a question whose answer is 31, then the advantages of the group, and pass@k for 3 right answers out of 20.

```python
import math
import re

def loose(text, truth):                                    # "the right number appears in the answer"
    return str(truth) in text

def strict(text, truth):                                   # the last \boxed{...} is exactly the number
    found = re.findall(r"\\boxed\{([^{}]*)\}", text)
    return bool(found) and found[-1].strip() == str(truth)

answers = ["\\boxed{31}", "\\boxed{30}", "\\boxed{29 or 30 or 31 or 32}", "I think 31 or 13", "\\boxed{13}", "\\boxed{31.0}"]
for text in answers:
    print(f"{text:<30} loose {loose(text, 31)!s:<6} strict {strict(text, 31)}")

rewards = [1.0 if strict(t, 31) else 0.0 for t in answers]
mean = sum(rewards) / len(rewards)
std = math.sqrt(sum((r - mean) ** 2 for r in rewards) / len(rewards))
print("advantages in this group:", [round((r - mean) / (std + 1e-6), 2) for r in rewards])

n, c = 20, 3                                               # 20 tries, 3 right
for k in (1, 5, 10):
    print(f"pass@{k}: {1 - math.comb(n - c, k) / math.comb(n, k):.2f}")
```

Running it prints:

```text
\boxed{31}                     loose True   strict True
\boxed{30}                     loose False  strict False
\boxed{29 or 30 or 31 or 32}   loose True   strict False
I think 31 or 13               loose True   strict False
\boxed{13}                     loose False  strict False
\boxed{31.0}                   loose True   strict False
advantages in this group: [2.24, -0.45, -0.45, -0.45, -0.45, -0.45]
pass@1: 0.15
pass@5: 0.60
pass@10: 0.89
```

The loose checker gives full reward to "29 or 30 or 31 or 32", and even to a sentence without any box. A model trained with it would learn exactly that. The strict checker refuses those, but also "31.0", which is right. Both errors teach a habit. In E04 you write one that accepts numbers in their different forms and nothing else. The advantages show the group baseline: the one right answer gets +2.24, all others −0.45. And with 3 of 20 right, one try succeeds in 15% of cases, ten tries in 89%.

## Real-life scenario

A team trains a model on programming tasks with RL. The pass rate on the training tasks rises from 30% to 85% in two days, which is too fast. What if they read a few of the solutions that passed? Many contain `sys.exit(0)` at the start: the tests counted a program that ended without an error as passed. The model had not learned to program, but to end the tests. They change the checker so that the tests themselves must report success, and rerun. The pass rate rises again, slowly, to 55%, and this time it is real.

## Common mistakes

- A checker that is too loose, or too strict.
- No format rule, so that the answer cannot be found.
- Questions that are all too easy or all too hard for the model.
- Reporting pass@k with the wrong formula.
- Using a reasoning model for questions that do not need thinking.

## Check yourself

1. Why does a group in which all answers are right teach nothing in GRPO?
2. 10 answers, 2 right: what is pass@1, and what is pass@5?
3. Name a task for which no checker can be written, and say what you would use instead.
4. What if your format reward is larger than your correctness reward?
