# Worked examples: Optimization and training stability

The numbers come from the lesson snippets and from my own run of the project. The digits are real data. The other examples are synthetic.

## Example 1. The edge of the cliff

In the ravine of lesson 1, plain SGD needs 140 steps at a learning rate of 0.03 and diverges at 0.041.

**Scenario.** You found a learning rate that works well, and you want to "play it a little safer *and* a little faster". *What if you go 40% higher?* You may fall off. The best rate often sits close to the edge, so for a long and expensive run choose a value somewhat below the best one in your sweep.

## Example 2. The unfair duel

On the digits, all with a constant rate and 3 seeds, validation accuracy:

| Learning rate | SGD | Adam |
|---|---|---|
| 0.01 | 0.812 | 0.976 |
| 0.1 | 0.962 | 0.879 |

**Scenario.** One colleague tests both at 0.01 and says Adam is far better. Another tests both at 0.1 and says SGD is far better. *Who is right?* Neither. Each compared a tuned optimizer with an untuned one. At their own best rates (0.3 and 0.01) both reach 0.976.

## Example 3. Eight tuned entries

| Entry | Best rate | Test accuracy (5 seeds) | Spread |
|---|---|---|---|
| SGD | 0.3 | 0.973 | 0.002 |
| Momentum | 0.1 | 0.978 | 0.004 |
| Adam | 0.01 | 0.980 | 0.005 |
| AdamW | 0.01 | 0.980 | 0.003 |
| SGD, warmup and cosine | 0.3 | 0.972 | 0.002 |
| Momentum, warmup and cosine | 0.1 | 0.979 | 0.002 |
| Adam, warmup and cosine | 0.01 | 0.980 | 0.003 |
| AdamW, warmup and cosine | 0.03 | 0.980 | 0.002 |

Logistic regression, with no tuning: 0.972.

**Scenario.** *Which one do you recommend?* Momentum and both Adams are the same within the noise. Plain SGD is slightly behind. A fair sentence is: "Use AdamW because it is easy to tune. Do not expect better accuracy from it here." And the baseline asks a harder question: is a network worth it on this small task?

## Example 4. A schedule can rescue a rate that is too high

Momentum at a rate of 0.3 ended with a training loss of 0.112. With warmup and cosine, the same top rate reached 0.006.

**Scenario.** *What if you had tested the schedule only at a low rate?* At 0.01 the schedule made things worse (0.173 instead of 0.095), because the average rate is about half the top. A schedule changes which rate is best, so tune again.

## Example 5. One bad batch

A single unscaled batch threw accuracy from 0.974 to 0.185. With clipping, it went from 0.973 to 0.980. The gradient norm was 45 instead of the usual 0.31.

**Scenario.** *What alarm would you set?* For example, warn when the norm is more than 10 times its recent median. It would have fired once in 400 steps, on exactly the right batch.

## Example 6. A customer who changes with the company

In prediction mode a customer aged 70 has a normalized value of 2.01. In training mode the value is 2.65 among young people and -2.65 among old ones.

**Scenario.** Support reports that "the app gives different answers for the same person". *What do you test first?* Score one row alone, then inside a batch. If the results differ, look for a missing `model.eval()`.
