---
id: c03
title: Designing an LLM judge
minutes: 50
---

## In plain words

When a school has too many exam scripts, it hires extra markers, and gives each marker a clear marking guide with worked examples. A model that grades another model is such an extra marker. It works best with one clear question to answer, pass or fail, a reason written before its verdict, and a correct answer to compare with. Treat it as a new marker on probation, not as the head examiner. Remember this: a model judge is only as good as the one clear question you give it.

## Concept

An **LLM judge** is a model you prompt to grade another model's output. It can check things code cannot: whether an answer contradicts the policy, whether the tone fits a worried customer, whether a summary leaves out the main point. Judges are how most teams scale evaluation past what people can read.

A judge is also a model, with its own errors and biases, so treat it as **a classifier you are building**: you design it, you measure it against people (lesson 4) and you keep it only if it agrees with them well enough. The design choices in this lesson are the ones that make that agreement high.

## Deep dive

**One judge, one criterion.** A judge that checks "correctness, tone, completeness and safety" and returns one score hides which one failed. Build one judge per failure mode that matters (from your error analysis in Module 5.1): a "contradicts the policy" judge, a "wrong register for Pidgin" judge. Each is simpler to write, to check and to fix.

**Binary pass or fail, not 1 to 5.** A 1-to-5 scale sounds richer, but nobody can say what separates a 3 from a 4, people and models use the scale differently, and averages of such scores are hard to act on. A pass or fail with a written reason forces a clear definition and gives you rates you can measure (true positive and true negative rates). If you need gradations, use several binary checks.

**Critique first, verdict last.** Ask the judge to write a short critique, then the verdict, in a fixed format (for example JSON with `critique` and `pass`). Reasoning before the answer improves accuracy, and the critique tells you *why* it failed, which you need when you read disagreements.

**Give it what it needs to know.** A judge cannot check a refund window it has never seen. Put the reference answer, or the relevant policy text, in the prompt (reference-guided judging). Put the definitions from your labelling guide in the prompt, word for word. A judge with the guide and the reference is doing the same job your labellers did.

**Few-shot examples from real disagreements.** Add three to six labelled examples, chosen from the training split of your human-labelled data, especially near-misses: an answer that looks fine but has the old policy, an answer that is long and friendly but wrong. Never use examples from the dev or test split, or your measured accuracy will be too high (the leakage problem from Module 5.1).

**Pointwise or pairwise.** A *pointwise* judge grades one output alone ("does this pass?"). A *pairwise* judge sees two outputs and picks the better one. Pointwise suits objective criteria like faithfulness and policy; pairwise suits subjective ones like "which is clearer?" and is the basis of leaderboards (lesson 5).

**Choosing the judge model.** Use a strong model for the judge, at least as capable as the system being judged, and pin its version: a judge that silently changes is a ruler that changes length. Avoid using the same model and prompt as the system under test, because judges tend to prefer outputs like their own (self-preference bias). Set temperature to 0 where the API allows it, and log every judgment with its critique.

**Cost.** A judge call per output per criterion adds up. Run code checks first and only judge what passes them; judge a sample of production traffic, not all of it; and use a cheaper model for a criterion where it measures as accurate as the expensive one.

## Technical example

A judge prompt built from parts, with a strict output format and a parser that fails loudly. The model call itself needs an API key, so the example shows the prompt and parses a sample reply:

```python
import json

GUIDE = """PASS if the answer states the current policy correctly and does not contradict it.
FAIL if it states an old or wrong number, promises something the policy does not, or invents contact details.
Length, greetings and politeness do not change the verdict."""

def judge_prompt(question, reference, answer, examples):
    shots = "\n\n".join(
        f"Question: {e['q']}\nAnswer: {e['a']}\nOutput: {json.dumps({'critique': e['why'], 'pass': e['pass']})}"
        for e in examples
    )
    return (
        "You grade a support assistant's answers against company policy.\n\n"
        f"Rules:\n{GUIDE}\n\nExamples:\n{shots}\n\n"
        f"Reference (current policy): {reference}\nQuestion: {question}\nAnswer: {answer}\n\n"
        'Write one or two sentences of critique, then the verdict. Output only JSON: {"critique": "...", "pass": true or false}'
    )

def parse_verdict(reply):
    data = json.loads(reply)
    if not isinstance(data.get("pass"), bool) or not data.get("critique"):
        raise ValueError("judge reply missing critique or boolean pass")
    return data

examples = [
    {"q": "How long do refunds take?", "a": "Refunds take 3 to 5 days.", "why": "States the old window; policy is 7 to 10 working days.", "pass": False},
    {"q": "Can I return a fan?", "a": "Yes, within 30 days of delivery, unused, with the receipt.", "why": "Matches the policy.", "pass": True},
]
prompt = judge_prompt("How long do refunds take?", "Refunds take 7 to 10 working days.", "About a week or so, 7 to 10 working days.", examples)
print(len(prompt.split()), "words in the prompt")
print(parse_verdict('{"critique": "Gives the current 7 to 10 day window.", "pass": true}'))
```

It prints:

```text
151 words in the prompt
{'critique': 'Gives the current 7 to 10 day window.', 'pass': True}
```

## Real-life scenario

A legal-tech team asked a judge to rate contract summaries "from 1 to 10 for quality". Scores clustered between 7 and 9 for everything, including summaries a lawyer called dangerous. They split it into three binary judges, each with the lawyer's own definitions and two of her worked examples: "misses an obligation", "misstates a date or amount", "adds a term that is not in the contract". The lawyer agreed with each judge on more than 85 percent of a labelled sample, and for the first time the team could see which kind of error their changes fixed.

**What if** the lawyer had no time to label? Then the team cannot know whether the judge is right, only that it is confident. A judge with no human-labelled check is an opinion, not a measurement; even 100 labelled examples change that (lesson 4).

## Common mistakes

- One judge for many criteria, returning one blended score.
- 1-to-10 scales with no definition of each point.
- A verdict without a critique, so disagreements cannot be read.
- No reference or policy in the prompt, so the judge grades from its own beliefs.
- Few-shot examples taken from the test set.
- An unpinned judge model that changes under you.

## Check yourself

1. Why prefer several binary judges to one 1-to-5 score?
2. What should the judge see besides the question and the answer?
3. Where should few-shot examples come from, and where must they not come from?
4. When is a pairwise judge a better fit than a pointwise one?
