# Project: Support Ticket Label Audit

## The real problem
A company routes support tickets with a model that is stuck at a disappointing accuracy. The team wants a bigger model. You think the labels are the problem. Prove it or disprove it with evidence, fix what an expert could fix in **one working day**, and leave behind a gate that keeps the data clean.

## What you build
A folder `m1.7-label-audit/` in **your solutions repo**.

### Data
`make_data.py` generates **synthetic** data (seeded) and says so in the README:
- `tickets.csv`: at least 5,000 tickets with `ticket_id`, `customer_id` (customers repeat), `created_at`, `text` (built from templates with varied wording) and `label` (at least 4 categories, one of them rare).
- Planted problems: 10 to 20% wrong labels, of which at least half follow a **systematic** rule (for example, tickets before a certain date use an old category), plus near-duplicate tickets (same customer, almost the same text).
- `truth.csv`: the true labels. It is used **only** to play the expert who answers review questions, and to grade the audit at the end.
- `votes.csv`: 200 tickets labelled by four simulated workers of different reliability, 40 of which are gold questions.

### Part A: do people agree?
1. `guideline.md`, two pages at most: the question, a definition per category, two clear and two borderline examples each, and what to do when unsure.
2. Percent agreement and kappa for each pair of workers, with the largest disagreements and what each suggests changing in the guideline.
3. Combined labels by majority and by weighted vote, compared with the truth, and the list sent to an expert.

### Part B: find and fix
1. A simple text model (TF-IDF and logistic regression in a Pipeline) with out-of-fold probabilities, using folds **grouped by customer**.
2. Your own label-error finder. Report its precision for the first 50, 100 and 300 flagged tickets.
3. **The budget:** the expert reviews 300 tickets. Compare spending that budget on random tickets and on flagged tickets, by accuracy on a clean, grouped test set, with at least 5 seeds.
4. Find the **systematic** error: show how you noticed it (for example, the error rate by month and category), and fix it with one written rule instead of row by row.
5. `corrections.csv`: ticket, old label, new label, reason. Nothing is deleted.

### Part C: keep it clean
1. `checks.py`: cell, file and shift checks, each marked stop, warn or repair, with a reason. Show it catching at least three broken batches that you create.
2. A near-duplicate check across the split, and the score with and without grouping.
3. `DATASHEET.md`: one page about the dataset.
4. `decision.md`: half a page to the manager. Buy the bigger model or not, with the numbers.

### Tests
At least 10 meaningful pytest tests, including: kappa on a hand-computed case; the finder never uses in-fold probabilities; no customer is on both sides of any split; the truth file is not read by the training code; corrections never delete rows; each planted broken batch is stopped; and clean data passes with no alarms.

## Out of scope
No deep learning, no labeling web app, no paid labeling services.

## Hints
- Put every read of `truth.csv` in one small module called `expert.py`. It makes the "truth is not used" test easy.
- Plot nothing until you have printed the error rate by month. The systematic error usually shows in a small table.
- If the finder flags mostly the rare class, check the per-class thresholds.
