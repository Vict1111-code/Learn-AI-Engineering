# Project: Customer Segments Audit

## The real problem
A subscription business has a "customer segments" slide built from a one-off k-means run. Nobody knows whether the segments are real, whether they would survive a refresh, or whether an unscaled income-like column drives them. You audit the segmentation and either rebuild it properly or recommend not using it.

## What you build
A folder `m1.5-segments-audit/` in **your solutions repo**.

### Data
`make_data.py` generates a **synthetic** `customers.csv` (seeded, at least 3,000 rows) with at least: `customer_id`, `age`, `visits_per_month`, `basket_value`, `yearly_spend` (large scale), `tenure_months`, and `hidden_segment` (kept in a separate file `truth.csv`, used **only** to grade your audit). Build in three real segments that differ on two or three columns, plus one high-variance column unrelated to them. State in the README that the data is synthetic.

### Part A: from scratch
`cluster.py` with `kmeanspp_init`, `assign`, `update_centers`, `inertia`, `kmeans` and `silhouette_score` (your exercise code, cleaned up), and `pca.py` with `pca_fit`, `pca_transform`, `pca_inverse`. Tests must show your k-means matches scikit-learn's inertia within 1% on a well-separated dataset (best of several starts), and your silhouette and PCA variance ratios match scikit-learn.

### Part B: the audit (`audit.py` writes `report.md`)
1. **The naive clustering.** Cluster the raw columns with `k=3`, one start. Report inertia and ARI against `truth.csv`.
2. **The fixes, one at a time.** Add scaling, then multiple starts (`n_init` of at least 10). Report inertia and ARI after each fix.
3. **Choosing k.** Table of inertia and silhouette for `k=2..8`, a stability score per `k` (bootstrap, at least 20 repeats, ARI against the full-data clustering), and the same table on a structureless dataset (uniform noise of the same size and ranges). Say which `k` you recommend and why, using all of the evidence.
4. **PCA view.** Explained-variance table, how many components you keep, and a reconstruction-error table. Cluster in the reduced space and report whether the segments change.
5. **Describe the segments.** For the chosen clustering, a one-sentence description per segment from its feature means (in original units), and the segment sizes.
6. **Honesty paragraph.** What can and cannot be concluded: synthetic data, the effect of scaling, what you would test in the real business before building campaigns.

### Tests
At least 8 meaningful pytest tests, including: seeded reproducibility, from-scratch k-means and PCA agree with scikit-learn on well-separated data, scaling uses means and standard deviations from the data you cluster, the structureless baseline is generated with the same size and ranges as the real data, bootstrap stability uses at least 20 repeats, and the report contains every section.

## Out of scope
No deployment, no deep-learning embeddings, no business-impact modelling.

## Hints
- Reuse your exercise code. Fix the seed and print it in the report.
- Compare the **same** `k` before and after each fix, so each fix has its own measured effect.
- Write the report generator last and make it fail if a section is empty.
