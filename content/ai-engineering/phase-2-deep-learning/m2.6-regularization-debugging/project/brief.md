# Project: The Debugging Playbook

## The real problem
In your team, the same training bugs come back every few months, and each time somebody loses two days. The person who knew the answer is on holiday. You are asked to write the document that saves those two days: a playbook that starts from what people *see*, and leads them to the cause with the cheapest test. Every entry must be **proved by an experiment that anybody can run again**. You will use this playbook yourself in Project 2 and in the whole of Phase 3.

## What you build
A **public** repository `training-playbook`, or a folder `m2.6-debugging-playbook/` in your solutions repo.

### Part A: eight sick runs
In `runs/`, one small script for each of at least **eight** symptoms, all on the same small dataset (for example the digits from scikit-learn) and in seconds on a CPU. Required:
1. flat from the start
2. first loss far too high
3. learns, but stops at a floor
4. `nan` at once
5. explodes
6. good in training, bad on validation because of **overfitting**
7. good in training, bad on validation because of an **evaluation bug**
8. validation too good to be true

Add more from your own experience if you can. Each script has a switch `--sick` and `--healthy`, and saves its log with your Module 1.6 tracker. The healthy version is your reference.

### Part B: the playbook
`PLAYBOOK.md`, with **one entry per symptom**, each at most half a page:

> **What you see** (with a small chart or five numbers from your log) · **Usual causes**, the most frequent first · **The cheapest test** that separates them, and what each result means · **The repair** · **How to prevent it** (a test, a check, or a line in the template) · **Proof:** the command that reproduces it

Begin with a page called "Start here": a decision tree of at most ten questions that leads from "it does not work" to the right entry.

### Part C: the doctor
1. `doctor.py`: your E02 `diagnose` plus the five checks from E04, as one command: `python doctor.py runs/<name>`. It prints the symptom and the playbook entry to read.
2. Add the five checks to your training template from Module 2.3, so that they run by themselves before every long training.
3. Run the doctor on all your sick and healthy runs and show the table: true symptom against the doctor's answer. Report its mistakes openly.

### Part D: the blind test
A playbook is only good if it works when you do *not* know the answer. Write `blind.py`: it picks one of your runs at random, sick or healthy, with a new seed, hides which one, and shows only the log. Diagnose **ten** runs with nothing but your playbook, and write down your answer *before* you look. Report your hit rate, and improve the entries that misled you.

### Part E: does regularization help here?
On 200 training images of your dataset, compare: nothing, dropout, weight decay, augmentation or noise, early stopping, and twice the data, with at least 5 seeds each. Then repeat it with 30% wrong labels. One table, and three sentences about what you learned.

### Tests
At least 10 meaningful pytest tests, including: every sick script shows its symptom and every healthy one does not; the doctor's order (a run with `nan` is never "healthy"); the five checks leave the model unchanged; and the blind test does not reveal the answer in its output or in file names.

## Out of scope
More than one GPU, distributed training, and bugs in other people's libraries.

## Hints
- Your best entries come from bugs you really had. Look through your notes and commits since Module 2.1.
- A good entry begins with the words a tired colleague would type: "loss does not go down".
- If the doctor confuses two symptoms, ask which *one more number* in the log would separate them. In the lesson, the gradient norm did.
- Ten blind runs that you got right with a poor playbook prove nothing. Ask a friend from class to try three.
