# Project: The Embedding Explorer

## The real problem
Your team wants to build a search that understands meaning, and somebody proposes: "Let us just use embeddings." Before anyone builds on them, you are asked to find out what such vectors really know, where they fail, and what they picked up from their training text. The team does not need another demo in which king minus man plus woman is queen. It needs **five findings it can trust**.

## What you build
A folder `m2.5-embedding-explorer/` in **your solutions repo**.

### Data
Download `data.py` below. It loads WikiText-2, about two million words of English Wikipedia articles, and gives you `neighbour_score`, a small fixed test. Do not commit the text.

### Part A: two kinds of vectors
1. `prepare.py`: tokens and vocabulary with your E01 code, words that appear at least 20 times. Report how many words and tokens you lose.
2. `count_vectors.py`: PPMI and a compression to 100 numbers, with your E02 code. For about 7,000 words use a *truncated* SVD, such as `torch.svd_lowrank` or `scipy.sparse.linalg.svds`. A full one is slow.
3. `skipgram.py`: your E03 model, 100 numbers, window 5, with thinning of frequent words. Write the pair creation with array operations. A Python loop over two million words is too slow.
4. Save both as files with the vocabulary inside, and write `load_vectors(path)`.

| | My mean `neighbour_score` | Time on 2 CPU cores |
|---|---|---|
| Random vectors | 0.00 | |
| Skip-gram, 5 passes, two seeds | 0.39 and 0.39 | 65 s |
| PPMI and SVD | 0.48 | 4 s |

At least one of your two should reach **0.40**, and the other **0.30**.

### Part B: the explorer
`explorer.ipynb`, a notebook that runs from top to bottom without errors, with:
1. functions `similar(word, k)`, `analogy(a, b, c, k)` and `odd_one_out(words)` that work with both kinds of vectors
2. a two-dimensional picture of about 60 words of your choice, by PCA. Say in one sentence what such a picture cannot show
3. the score per group for both kinds of vectors

### Part C: five findings
`FINDINGS.md`. Each finding has: a **claim** in one sentence, the **evidence** (numbers or lists that the notebook prints), a **test that could have proved you wrong**, and **what it means** for the search project. Cover these five questions:
1. **Which method is better here, and for which words?** Look at the groups, not only the mean.
2. **What did the text put in?** Find one word whose neighbours reveal which articles are in the corpus. *Hint: look at a musical instrument.* Prove it by counting in the text.
3. **Do analogies work?** Write 30 of three different kinds *before* you test them. Report the share that is right, with and without the rule that forbids the question words.
4. **Which bias is there?** Compare the similarity of at least 10 jobs to "he" and to "she". Use both kinds of vectors and two seeds. Which results are stable, and which are noise?
5. **One of your own.** For example frequency (are rare words worse?), opposites, or the window size.

A finding may be negative. "Analogies mostly fail with this little text" is a good result if you show it.

### Tests
At least 10 meaningful pytest tests, including: the vocabulary is the same on every run; PPMI on a small table you worked out by hand; unknown words are handled in every explorer function; an analogy never returns a question word; saving and loading gives the same neighbours; and a small artificial text in which you know which words must be close.

## Out of scope
Pretrained vectors, embedding models from an API, transformers, and a web page.

## Hints
- Develop on the first 200,000 words.
- The scores are the same for a word pair in any order. If yours are not, you forgot to scale the lengths.
- Keep the notebook small. Move everything longer than ten lines into `.py` files, and clear large outputs before you commit. The audit reads the code and the text, not the pictures.
- Do not compare a vector of one training run with a vector of another. Compare *neighbours*.
