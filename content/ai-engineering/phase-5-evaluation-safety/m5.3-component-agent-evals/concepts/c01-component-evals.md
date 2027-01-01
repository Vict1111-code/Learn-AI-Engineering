---
id: c01
title: Evaluating a pipeline one component at a time
minutes: 50
---

## In plain words

A restaurant meal can go wrong at the door, in the store room or at the stove: the waiter wrote the wrong order, the store gave the wrong fish, or the cook burned it. Tasting the plate tells you it is bad, not where it went wrong. An AI pipeline is the same: it sorts the question, looks up information, then writes an answer. Test each step on its own, and when the final answer is wrong, find the first step that went wrong. Remember this: test the parts, or you will fix the wrong one.

## Concept

Most AI products are pipelines, not single model calls. A support assistant might **route** the question (refund, delivery, account), **retrieve** a few policy passages, **generate** an answer from them, and **check** the answer before sending it. An end-to-end eval tells you the final answer got worse. It does not tell you which step broke.

A **component eval** scores one step on its own, with its own inputs, its own expected outputs and its own metric:

| Component | What a good output is | Typical metric |
|---|---|---|
| Router or classifier | The right category | Accuracy, per-class precision and recall, confusion matrix |
| Retriever | The passages a person marked relevant, near the top | Recall@k, precision@k, MRR, nDCG |
| Generator | An answer that uses the passages correctly | Faithfulness (no claims beyond the passages), correctness |
| Tool caller | The right tool with the right arguments | Tool accuracy, argument match (lesson 2) |
| Guard or checker | Blocks bad outputs, lets good ones through | TPR and TNR, as for a judge (Module 5.2) |

You still keep the end-to-end eval. The two answer different questions: end-to-end says *whether* users are worse off; component evals say *where* to look.

## Deep dive

**Retrieval metrics.** For each test question you have the ids the retriever returned, best first, and the set a person marked relevant.

- **Recall@k**: the share of relevant passages that made it into the top k. If the answer needs two passages and only one is retrieved, the generator cannot succeed, however good it is.
- **Precision@k**: the share of the top k that are relevant. Low precision fills the prompt with noise and costs tokens.
- **Reciprocal rank**: 1 divided by the position of the first relevant passage. **MRR** is its mean over questions. It matters when the generator leans on the top result.
- **nDCG@k**: rewards relevant passages more the higher they sit (each position's gain is divided by log2 of position + 1), then divides by the best possible score so it lies between 0 and 1.

For RAG, recall@k is usually the first number to watch: a passage that was never retrieved cannot be used.

**Generator metrics.** Hold the retrieved context fixed and vary only the generator. Two questions: is every claim in the answer supported by the context (**faithfulness**), and does the answer address the question correctly (**correctness**)? Both are usually LLM-judged with a validated judge (Module 5.2), but simple code checks catch a lot, such as figures that appear in the answer but nowhere in the context.

**Attribute each failure to a component.** When an end-to-end case fails, ask in order: was the route right? Was the needed passage retrieved? Was the answer faithful to what was retrieved? The first "no" is where the failure belongs. Counting these gives you a table like "60 percent of failures start at retrieval", which tells the team what to fix first. This is error analysis (Module 5.1) with the pipeline's structure added.

**Build component datasets from the end-to-end one.** You do not need a separate labelling project per component. For each golden question, record the correct route and the relevant passage ids once; then every run of the pipeline can be scored at each step.

**Watch the interfaces.** Components are often tuned separately and then fail together: a retriever that returns 20 short chunks may score well on recall@20 while the generator only reads the first 5. Score each component at the setting the pipeline actually uses (k = 5 if the prompt holds 5 passages).

## Technical example

Score two retrievers on the same questions, then attribute end-to-end failures to the first component that went wrong:

```python
import math

def recall_at_k(got, want, k):
    return len(set(got[:k]) & want) / len(want)

def ndcg_at_k(got, want, k):
    dcg = sum(1 / math.log2(i + 1) for i, g in enumerate(got[:k], start=1) if g in want)
    ideal = sum(1 / math.log2(i + 1) for i in range(1, min(k, len(want)) + 1))
    return dcg / ideal

questions = {
    "q1": {"want": {"p3", "p7"}, "old": ["p3", "p1", "p7", "p2"], "new": ["p3", "p7", "p1", "p2"]},
    "q2": {"want": {"p5"}, "old": ["p9", "p8", "p5", "p1"], "new": ["p5", "p9", "p8", "p1"]},
    "q3": {"want": {"p2", "p4"}, "old": ["p2", "p4", "p6", "p1"], "new": ["p2", "p6", "p1", "p8"]},
}
for name in ("old", "new"):
    r = sum(recall_at_k(q[name], q["want"], 3) for q in questions.values()) / len(questions)
    n = sum(ndcg_at_k(q[name], q["want"], 3) for q in questions.values()) / len(questions)
    print(f"{name}: recall@3 {r:.3f}  nDCG@3 {n:.3f}")

failures = [
    {"route_ok": True, "retrieved_ok": False, "faithful": True},
    {"route_ok": True, "retrieved_ok": True, "faithful": False},
    {"route_ok": False, "retrieved_ok": False, "faithful": True},
    {"route_ok": True, "retrieved_ok": False, "faithful": False},
    {"route_ok": True, "retrieved_ok": True, "faithful": False},
]
blame = {}
for f in failures:
    first = next(step for step in ("route_ok", "retrieved_ok", "faithful") if not f[step])
    blame[first] = blame.get(first, 0) + 1
print(blame)
```

It prints:

```text
old: recall@3 1.000  nDCG@3 0.807
new: recall@3 0.833  nDCG@3 0.871
{'retrieved_ok': 2, 'faithful': 2, 'route_ok': 1}
```

The new retriever ranks better (higher nDCG) but loses a relevant passage on q3, so recall drops: a change that looks like a win on one metric can hurt the answers. And two of five failures start at retrieval, two at generation, one at routing.

## Real-life scenario

An insurance company's claims assistant dropped from 81 to 72 percent correct after a "small" change: the team had switched to smaller chunks to save tokens. The prompt and model had not changed, but everyone first suspected the model. A component eval on the 200 golden questions showed recall@5 had fallen from 0.88 to 0.71: policy clauses were now split across chunks, and the half that held the exclusion often did not make the top 5. They kept small chunks but retrieved 8 and added each chunk's neighbour, and recall@8 went back to 0.90.

**What if** they had only had the end-to-end number? They would likely have spent a week on prompt changes that could not fix a missing passage.

## Common mistakes

- Only measuring end to end, so every regression starts a guessing game.
- Scoring the retriever at k = 20 when the prompt uses 5.
- Judging the generator on contexts that differ between runs, so you cannot tell whether the generator or the retrieval changed.
- Reporting precision alone for a retriever, when a missed passage (recall) is what breaks answers.
- Building a separate dataset per component instead of labelling the route and relevant passages once on the golden set.

## Check yourself

1. Why does recall@k usually matter more than precision@k for RAG?
2. A new retriever raises nDCG but lowers recall. What could that mean for answers?
3. In what order do you attribute a failure to components, and why that order?
4. Your prompt holds 4 passages. At what k do you report retrieval metrics?
