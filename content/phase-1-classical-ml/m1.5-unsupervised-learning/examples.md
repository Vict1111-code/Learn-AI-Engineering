# Worked examples: Unsupervised learning

All data below is synthetic and generated with fixed seeds. Every number is the output of the matching lesson snippet.

## Example 1. Income bands pretending to be segments

900 customers with three hidden segments (age and visits differ) plus an unrelated `income` column in the tens of thousands. On raw columns k-means agrees with the hidden segments at ARI -0.001, which is chance. After standardising, ARI is 0.963.

**Scenario.** A marketing team builds campaigns on "segments" from unscaled data. *What if they never check the groups against anything?* They launch three campaigns aimed at income bands they could have drawn with a ruler.

## Example 2. One start versus ten

Same standardised data, 20 different seeds. With one random start the final inertia ranged from 254.7 to 633.4. With ten starts every seed returned 254.7.

**Scenario.** A teammate runs the clustering once, gets 633.4, and ships it. *What if you rerun with `n_init=10`?* The same code gives a solution that is more than twice as tight, and the answer stops depending on a random seed.

## Example 3. The elbow that is really there

Four real groups: inertia falls from 3705.6 (`k=3`) to 1169.3 (`k=4`) and then only to 1030.3 (`k=5`). Silhouette peaks at 0.676 for `k=4`, and stability at `k=4` is 0.998 against 0.800 at `k=7`.

**Scenario.** A product manager asks for seven segments "to be safe". *What if you show the stability numbers?* Seven clusters cut real groups at arbitrary places, so the segments would change every time the model is retrained.

## Example 4. A best k for nothing

Uniform noise with no groups still gives silhouette between 0.367 and 0.387, peaking at `k=4`. Stability at `k=4` is 0.850. Real data at `k=4` scores 0.676.

**Scenario.** An analyst reports "the best k is 4, silhouette 0.387" for a dataset that is mostly noise. *What if you run the same check on structureless data of the same size?* The baseline is 0.387 too, so the "finding" is an artefact.

## Example 5. Twenty columns, three factors

20 observed columns built from 3 hidden factors plus noise. The first three principal components carry 99% of the variance. Reconstruction error: 6.2615 (1 component), 0.2120 (3), 0.1813 (5), 0.0000 (20).

**Scenario.** A team wants to store sensor data cheaply. *What if they keep only three components?* They keep almost all of the signal and lose mostly noise, at about 15% of the storage.

## Example 6. Units change the answer

Multiplying one column by 1,000 (same quantity, smaller units) makes the first component carry 100% of the variance. After standardising, the first component carries 49.4%.

**Scenario.** A pipeline switches one feed from metres to millimetres during a data migration. *What if PCA runs on raw columns?* The first component quietly becomes "the column that changed units", and every downstream model shifts.
