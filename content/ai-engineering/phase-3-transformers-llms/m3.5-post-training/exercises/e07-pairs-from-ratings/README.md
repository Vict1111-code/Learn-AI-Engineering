# E07. Preference pairs from ratings

**Scenario.** An agritech team in Kaduna let its model write four answers to each farmer's question, and extension officers rated every answer from 1 to 5. DPO does not eat ratings. It eats **pairs**: this answer is better than that one. How you turn ratings into pairs decides what the model learns, and after training, two numbers tell you whether DPO did what you hoped. You write both halves.

Only the Python standard library and NumPy are needed.

**Task.** `ratings` is a list of lists: `ratings[q]` holds the scores of the answers to question `q`, in the order they were written.

- `all_pairs(ratings, min_gap=1)`: every pair of answers to the same question whose scores differ by at least `min_gap`. Returns a list of `(question, chosen, rejected)`, with `chosen` the index of the higher score. Order: by question, then by the smaller of the two indices, then by the larger one. Equal scores never make a pair, whatever `min_gap` is.
- `best_against_worst(ratings, min_gap=1)`: at most one pair per question: the **first** answer with the highest score against the **first** answer with the lowest score. Skip a question whose gap is smaller than `min_gap`, or that has fewer than two answers.
- `reward_accuracy(policy_good, policy_bad, ref_good, ref_bad)`: after DPO training, the share of pairs where the chosen answer gained more log-probability against the reference than the rejected one: `(policy_good − ref_good) > (policy_bad − ref_bad)`. Inputs are lists or arrays of the same length. Raise `ValueError` if they are empty.
- `chosen_fell(policy_good, ref_good)`: the share of pairs where the chosen answer is now **less** likely than under the reference model.

**Why this is a piece of the project.** The project builds pairs from your GPT's own samples, and then reports what DPO changed. Both numbers go into the report.

**What if** you use `all_pairs` with four answers rated 5, 4, 4, 1? You get five pairs, and the answer rated 1 is in three of them. The model learns mostly "not like that one". With `best_against_worst` you get one clean pair. Many teams use the second, or at least a `min_gap` of 2.

**What if** `reward_accuracy` is 0.9 but `chosen_fell` is 0.8? DPO learned to tell the answers apart mostly by making the bad ones much less likely, and it also lowered the good ones. Read samples before you call it a success, as Example 3 of this module warns.
