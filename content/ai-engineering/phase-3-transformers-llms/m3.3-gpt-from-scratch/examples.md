# Worked examples: Build GPT from scratch

## Example 1. Is this first loss all right?

| Vocabulary | First loss | Verdict |
|---|---|---|
| 4,096 | 8.35 | fine, `log(4096)` is 8.32 |
| 4,096 | 12.1 | starting values too large |
| 65 | 4.2 | fine, `log(65)` is 4.17 |
| 4,096 | 2.0 | impossible for an untrained model: look for a leak |

**Scenario.** *What if the first loss is right, but does not fall?* Then look at the learning rate, at the optimizer (does it know the parameters?) and at the gradients.

## Example 2. Who is better?

Model A: loss 1.45 per letter. Model B: loss 3.51 per token, with 3.494 characters per token.

```python
import math

print(f"A: {1.45 / math.log(2):.2f} bits per character")
print(f"B: {3.51 / 3.494 / math.log(2):.2f} bits per character")
```

It prints:

```text
A: 2.09 bits per character
B: 1.45 bits per character
```

**Scenario.** *What if they were measured on different texts?* Then even bits per character say little. Some texts are simply easier to predict than others.

## Example 3. How long will it take?

One step takes 0.56 seconds. 2,000 steps are about 19 minutes. **Scenario.** *What if you double `d`?* The blocks have four times as many parameters, so count on up to four times as long. Measure 20 steps before you plan the night.

## Example 4. Four curves

| Training | Validation | What now? |
|---|---|---|
| falls | falls | keep going |
| falls | rises | more text, smaller model, dropout, or stop here |
| flat at `log(vocab)` | the same | bug: optimizer, learning rate or gradient |
| almost 0 | almost 0 | bug: `y` is not moved, or the mask is missing |

## Example 5. What does the sample tell you?

> The city of Lagosa , which is the first of the city 's largest city in the city of the city .

**Scenario.** Your manager says: "It is broken." *What do you answer?* The grammar of short pieces is right, so the model has learned something. The circles come from always choosing the most probable token. The missing facts come from the size and the small amount of text. These are three different things, with three different solutions.
