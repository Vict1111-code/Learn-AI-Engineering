# E07. Three labellers: agreement beyond two people

**Scenario.** E02 checked two labellers. For the Pidgin slice, Kora Home asks three support agents from Lagos, Enugu and Port Harcourt to label every answer as `correct`, `partial` or `wrong`, because one speaker's sense of "correct Pidgin" is not enough. Cohen's kappa only works for two people. You compute **Fleiss' kappa**, which works for any fixed number of labellers, take the majority label as the gold answer, and list the answers where no majority exists, for the next guideline meeting.

Only the Python standard library is needed.

**Task.** In `solution.py`. `labels` is a list with one entry per item; each entry is the list of labels the labellers gave it (same number for every item). `categories` is the list of allowed labels.

- `count_table(labels, categories)`: one row per item, with the number of labellers who chose each category, in the order of `categories`. Raise `ValueError` if `labels` is empty, items have different numbers of labels, there are fewer than 2 labels per item, or a label is not in `categories`.
- `fleiss_kappa(labels, categories)`: with `N` items, `n` labellers and counts `n_ij`:
  - per item, `P_i = (sum_j n_ij² - n) / (n (n - 1))`, the share of labeller pairs that agree; `P_bar` is their mean;
  - per category, `p_j = (sum_i n_ij) / (N n)`; chance agreement `P_e = sum_j p_j²`;
  - kappa `= (P_bar - P_e) / (1 - P_e)`, rounded to 4 places; return `1.0` when `P_e == 1`.
- `majority(labels)`: per item, the label chosen by **more than half** of the labellers, or `None` if no label has that many.
- `no_majority(ids, labels)`: the ids (same order as `labels`) whose item has no majority.

**Why this is a piece of the project.** The project's labelling guide must show measured agreement. With three labellers per slice, Fleiss' kappa is the number you report, and the items with no majority are the ones that show where the guide is still unclear.

**What if** two labellers always agree and the third never does? Kappa falls, but it does not say who is out of step. Compute Cohen's kappa for each pair too (E02): the odd one out has low kappa with both others.

**What if** you just drop the items with no majority? The dataset gets easier than real traffic, because the hard cases are exactly the ones people disagree on. Fix the guide and label them again instead.
