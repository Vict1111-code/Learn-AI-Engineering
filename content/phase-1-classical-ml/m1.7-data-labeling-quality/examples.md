# Worked examples: Data labeling and quality

All data below is synthetic and generated with fixed seeds. Every number is the output of the matching lesson snippet.

## Example 1. Two pairs, 92% each

Pair one labels balanced classes: agreement 0.922, kappa 0.845. Pair two labels a class that appears 5% of the time: agreement 0.916, kappa 0.294. When the first person in pair two says "urgent", the second agrees 38% of the time.

**Scenario.** A supplier's contract promises "at least 90% agreement between labellers". *What if you accept that clause for a rare class?* Pair two passes, and you pay for labels that are close to useless. Ask for kappa, and for agreement on the rare class.

## Example 2. Rare is not the same as hard

With clear rules, the same 5% class reaches agreement 0.988 and kappa 0.883.

**Scenario.** A manager says "urgent messages are just too rare to label well". *What does this example say?* The rules are the problem, not the rarity. An hour spent on the guideline beats ten thousand more labels.

## Example 3. The same afternoon, spent two ways

15.2% of labels are wrong. Reviewing 400 random rows moves test accuracy from 0.762 to 0.791. Reviewing the 400 most suspicious rows moves it to 0.817. All labels clean would give 0.846.

**Scenario.** You have one expert for one afternoon. *What do you put in front of her?* The flagged rows: 78.2% of them are wrong, so most of her time goes into real corrections instead of confirming good labels.

## Example 4. The suspicious row that was right

About one flagged row in five in Example 3 had a correct label.

**Scenario.** A teammate writes a script that deletes everything flagged. *What if it runs every night?* The dataset slowly loses its unusual but correct cases. The model improves on easy tickets, gets worse on the hard ones, and the average score hides it.

## Example 5. No duplicates, yet full of copies

1,511 rows, 0 exact duplicates. Random split: accuracy 0.95. Copies of a record kept on one side: 0.633.

**Scenario.** A crop disease model scores 95% in the lab and fails on the first farm. *What if there were ten photos of each plant?* It had learned to recognise plants, not diseases. Split by plant and the lab score would have warned you.

## Example 6. A valid file that was wrong

Prices arrive in kobo instead of naira. Every cell is a positive number and nothing is missing. The median is 100 times last week's.

**Scenario.** The nightly job is green and the shop's prices are absurd. *Which check was missing?* A comparison of medians between batches, set to stop when the value moves by more than a factor of two.
