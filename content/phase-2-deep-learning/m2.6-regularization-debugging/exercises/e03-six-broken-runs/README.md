# E03. Six broken training runs
**Scenario.** It is your first week. Six training scripts were left behind by somebody who has moved on. Each has **one** bug. None of them crashes. You have the scripts and the symptoms, exactly as in real life.

| Function | What people complain about |
|---|---|
| `run1` | "The loss does not move at all. I have already tried five learning rates." |
| `run2` | "The loss is `nan` from the first step. The data has no `nan`, I checked." |
| `run3` | "With batches of 8 it was fine. With batches of 300 the loss jumps up and stays high." |
| `run4` | "It learns, but the loss never gets below 0.74, although almost every answer is right." |
| `run5` | "89% on validation! But customers say it is no better than a coin." |
| `run6` | "Training accuracy is great. The same model on the evaluation server is terrible." |

**Task.** Repair each function in `solution.py`. Change as little as possible: every repair is one to three lines. Keep the names, the arguments and the keys of the returned dicts, and leave the learning rates and the models alone.

**How to work.** For each run: read the symptom, write down *two* possible causes, and think of a print or a small test that tells them apart. Only then read the code line by line. If you read the code first, you will find the bug here, and learn nothing for the next one.

**What if** a script had two bugs? In real life it often does. Repair one, measure, and write down the new numbers. If you change two things at once and the result improves, you do not know why.
