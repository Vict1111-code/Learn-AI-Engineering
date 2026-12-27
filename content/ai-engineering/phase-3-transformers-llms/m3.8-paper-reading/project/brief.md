# Project: Seven Papers, Four Questions Each

## The real problem

Every AI engineer is asked sooner or later: "Have you read the paper?" Reading is not enough. You need notes you can find again, that say what a paper actually showed, and that your colleagues can trust. In this project you build the core of such a notes folder: one short summary per paper, all in the same form.

## What you build

A folder `notes/` in your repository with **seven** Markdown files, one per summary:

1. Attention Is All You Need (https://arxiv.org/abs/1706.03762)
2. Language Models are Few-Shot Learners (https://arxiv.org/abs/2005.14165)
3. Scaling Laws for Neural Language Models (https://arxiv.org/abs/2001.08361) **together with** Training Compute-Optimal Large Language Models (https://arxiv.org/abs/2203.15556), in one summary
4. Training language models to follow instructions with human feedback (https://arxiv.org/abs/2203.02155)
5. Direct Preference Optimization (https://arxiv.org/abs/2305.18290)
6. Chain-of-Thought Prompting Elicits Reasoning in Large Language Models (https://arxiv.org/abs/2201.11903)
7. Efficient Memory Management for Large Language Model Serving with PagedAttention (https://arxiv.org/abs/2309.06180)

### Each summary

- First line: `# <title of the paper>`, then the arXiv link and the version you read.
- `## Problem`: what failed before, and why it mattered.
- `## Idea`: one plain sentence, then how it works.
- `## Evidence`: the main result, its baseline, and at least one number with what it measures.
- `## Limitation`: what the experiments do not cover, with a reason. Not "it needs a lot of compute".
- Optional: `## What I would test`.
- 150 to 450 words, in your own words. Quote at most 15 words at a time.

The scaling summary must explain **both** papers and where they disagree.

### A connections file

`notes/README.md` (not counted as a summary): the reading order, and at least four connections between the papers in your own words. For example: which paper answers a problem of another one.

### At least one number you checked

In at least two summaries, write one number you checked yourself and how: a parameter count, a compute estimate, a gain with its noise. The exercises of this unit are good starting points, but a different check counts more.

### Check the form

Download `check_notes.py` from the project files, put it next to your `notes/` folder, and run:

```text
python check_notes.py notes
```

It checks the form only: files, sections, links, length, quotations. It cannot tell whether you understood. The audit reads that.

## Out of scope

Reproducing experiments, and papers beyond these seven. Add more later; that is how a notes folder grows.

## Hints

- Do pass 1 on all seven papers first (about an hour in total). Then pass 2, one paper per sitting.
- GPT-3 and InstructGPT are long. Read their introductions, the main results and their own sections on limitations.
- The "Example report" tab shows a summary of a paper that is not in the list.
- If an abstract and a table disagree, believe the table, and say so.
