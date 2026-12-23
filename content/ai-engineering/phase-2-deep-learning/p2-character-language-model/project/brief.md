# Project 2: Three models that write

## The real problem
Your company wants to know what a transformer is really worth. A consultant says: "Everything needs a transformer now." A senior engineer says: "Counting letters gets you most of the way." Both are guessing. You are asked to find out on a small, honest example: build all of them on the same text, measure what each step brings, and explain **which piece of the transformer earns its place**.

## What you get
Download both files from **Project files** below, put them in your project folder, and do not edit them.

- `data.py` loads about 1.1 million characters of Shakespeare (public domain, 65 different characters) with a fixed split.
- `check_submission.py` tests your models before you submit and writes `check_report.json`. It takes a few minutes.

## What you build
A **public** repository. This is the second project that employers will open.

1. **`lm.py`: three models, one interface.** Token numbers `(B, T)` go in, logits `(B, T, 65)` come out, and position `t` sees nothing later than `t`.
   - **Bigram:** a table with 65 by 65 numbers.
   - **MLP:** embeddings of the last characters, 8 to 16 of them, and one or two hidden layers.
   - **Transformer:** context 64, with token and position vectors, causal self-attention with several heads, layer norm, residual connections and a small MLP. **Write the attention yourself**, and show in a test that it gives the same result as `F.scaled_dot_product_attention`. For training you may use the faster one.
2. **`train.py`:** `python train.py --model transformer --steps 3000 --seed 0 --out checkpoints/transformer.pt`, built on your template. The same command gives the same weights on the CPU.
3. **`sample.py`:** `python sample.py --checkpoint FILE --prompt "ROMEO:" --n 200 --temperature 0.8 --seed 1` prints the prompt and the new characters, and nothing else.
4. **A counting baseline:** how often does each character follow the last 1, 2, 3 and 4 characters? Mix short and long groups, so that a group that was never seen does not cost you everything.
5. **Three seeds** for the MLP and the transformer, with mean and spread.
6. **Ablations:** at least four changed transformers, one change each, for example without positions, without residual connections, with one block, or with attention that reaches back only a few characters. Write your prediction down **before** each run.
7. **`samples.md`:** three temperatures, with prompt and seed chosen in advance, the *first* outputs, and the result of a copy check on 3,000 characters.
8. **`report.md`,** one to two pages: the answer to the question in the first two sentences, one table, one chart with learning curves, the ablations next to your predictions, what the models cannot do, and what you did not test.
9. **Tests:** at least 12, including: changing later characters never changes earlier outputs, for all three models; your attention equals PyTorch's; the first loss is near `log(65)`; each model can memorize one batch; training is repeatable; short texts work; and the copy check on a small example.

## The numbers to beat
All are losses on the **test** text, lower is better. Mine come from two CPU cores.

| | Test loss | Time to train |
|---|---|---|
| Knows nothing | 4.17 | |
| Bigram | 2.50 | 1 s |
| **Needed: bigram** | **2.52** | |
| Counting, 4 characters back | 1.76 | a few seconds |
| MLP, 12 characters back, 158,000 weights, 3 seeds | 1.76 to 1.78 | 45 s |
| **Needed: MLP** | **1.90** | |
| Transformer, 818,000 weights, 3,000 steps, 3 seeds | 1.64 to 1.68 | 5 to 6 min |
| **Needed: transformer** | **1.72** | |

Look at the third and the fourth model: in my run, **counting was as good as the MLP**. Your report has to deal with such results, not hide them.

## A warning about short experiments
After 1,000 steps, a transformer whose attention reached back only about 5 characters was *better* than my full one on the validation text (1.753 against 1.774). After 3,000 steps, the full one was clearly ahead (1.514 against 1.561). If I had stopped at 1,000, I would have reported that a long context is useless. So run your ablations long enough, or say openly that your conclusion holds only for short training.

And this is what a missing mask looks like: a loss of 0.055 after 300 steps, and a model that writes "MO:MO:MO:".

## Before you submit
1. Run `python check_submission.py` until every check passes, and commit `check_report.json` and the three checkpoints (together about 4 MB).
2. Clone your repository into a new, empty folder, follow your README, and run it again.
3. Do not commit the downloaded text.

## Out of scope
Tokenizers, rotary positions, a KV cache, larger models, a GPU (allowed, but not needed) and fine-tuning. Phase 3 covers them.

## Hints
- The three guides follow the order of the work. Read the first one today and the second when your MLP is ready.
- If the transformer stops near 2.5, it behaves like a bigram: it probably does not use the attention at all.
- If it is much slower than mine, check that your attention works on whole tensors and has no loop over the positions.
- `torch.use_deterministic_algorithms(True)` shows you which operations can spoil repeatable training.
