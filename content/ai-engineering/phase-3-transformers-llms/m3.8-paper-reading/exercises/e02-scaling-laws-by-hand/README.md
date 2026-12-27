# E02. Scaling laws by hand

**Scenario.** Two papers on scaling disagree. Kaplan and others (2020) say: with ten times more compute, make the model much larger and add only a little data. Hoffmann and others (2022), the Chinchilla paper, say: grow model and data equally, about 20 training tokens per parameter. You check their main numbers yourself, with the rule of thumb that both use: training costs about 6 FLOPs per parameter per token.

Only the Python standard library is needed. `N` is the number of parameters, `D` the number of training tokens, `C` the compute in FLOPs.

**Task.**

- `train_flops(N, D)`: `6 · N · D`.
- `tokens_per_parameter(N, D)`: `D / N`.
- `compute_optimal(C, tokens_per_param=20)`: the `N` and `D` that use the budget `C` exactly with `D = tokens_per_param · N`. Returns `(N, D)` as floats.
- `growth(compute_factor, exponent)`: if the best model size grows like `C^exponent`, how many times larger should the model be when the compute grows by `compute_factor`?
- `undertrained(N, D, tokens_per_param=20)`: true if the model saw fewer tokens than the rule asks for.

The tests use the papers' own numbers. GPT-3: 175 billion parameters, 300 billion tokens, 3.14·10²³ FLOPs in its appendix table. Gopher: 280 billion parameters, 300 billion tokens. Chinchilla: 70 billion parameters, 1.4 trillion tokens. Chinchilla's table 3: 5.76·10²³ FLOPs for a 67 billion model with 1.5 trillion tokens. Exponents for the model size: 0.73 (Kaplan) and about 0.5 (Chinchilla).

**What if** you apply the 20-tokens rule to Gopher's budget? You get a model of about 65 billion parameters trained on 1.3 trillion tokens, close to what DeepMind then trained as Chinchilla. A rule of thumb from one paper predicts the main experiment of that paper. That is a check, not a proof: the rule came from the same experiments.
