---
id: c03
title: "Judging a language model, and writing it down"
minutes: 45
---

## In plain words

A cook who says "my stew is the best" proves nothing, even if one spoonful tasted good. A fair judge tastes it blind, next to a simple stew, and asks what happens if one ingredient is left out. Judging your model is the same: the loss on text it never saw, samples that you did not pick for their beauty, and experiments where you remove one piece at a time. Then you write it down so clearly that another engineer can repeat it. Remember: a good report shows the numbers, the noise between runs, and what the model cannot do.

## Concept

A sample that looks like Shakespeare is fun, and proves very little. The model could be copying whole lines. A low loss is a measurement, and it does not tell you what the model *cannot* do. In this last part you judge your model from three sides: the loss on unseen text, the behaviour in samples, and experiments in which you take one piece away. Then you write a report that lets another engineer trust your conclusions without running your code.

## Deep dive

**The loss, with a comparison.** Always in one table: knows nothing, single letters, bigram, counting, MLP, transformer. The same test text, and for your own models the mean and the spread over at least 3 seeds. A difference that is smaller than the spread is not a result.

**Samples, fairly.** Decide the prompt, the temperature and the seed *before* you look. Show the first sample, not the best of twenty. Show several temperatures side by side. Describe what you see: are the words real? Do names appear in capitals with a colon? Does a sentence make sense from beginning to end? You will find that form comes long before meaning.

**Is it copying?** Take 3,000 generated characters and search for the longest piece that also stands in the training text. In my run it was 25 characters long: the end of a word, then "QUEEN MARGARET:" and "What". This is normal, because such pieces occur many times. A copied piece of 200 characters would be memorizing.

**Take one piece away.** This is called an **ablation**, and it is the most convincing part of the report. Train with the same seed and the same steps, but without the positions, without the residual connections, with one block instead of four, or with a context of 8 instead of 64. The increase in the loss is the *price* of the missing piece. Change one thing at a time.

**Predictions first.** Write down what you expect *before* each experiment. In the report, show the prediction next to the result. Being wrong here is not a weakness. It is the most interesting paragraph.

**The report, one to two pages.** The question, and the answer in two sentences. The table. One chart with the learning curves. Three samples. The ablations with predictions. What the model cannot do. What you would try with ten times more time, and why. How to run everything again.

**Say what you did not test.** One text, one language, one small size: your conclusion holds for these. "Transformers are better than MLPs" is too large. "On one million characters of Shakespeare, with these sizes and this training time, the transformer reached 1.65 and the MLP 1.77" is a sentence that nobody can attack.

**For your portfolio.** This is a project that recruiters open. A picture of the curves and one honest sample at the top of the README, then the table. And be ready to explain every line of the attention. That is the question they will ask.

## Technical example

A tool for the copy check. It finds the longest generated piece that also stands in the source.

```python
def longest_copy(generated, source):
    best, length = "", 0
    for start in range(len(generated)):
        while start + length < len(generated) and generated[start:start + length + 1] in source:
            length += 1
            best = generated[start:start + length]
    return best

source = "to be, or not to be, that is the question: whether tis nobler in the mind to suffer"
for name, text in (("new", "the mind is a question of being, or that is all"),
                   ("copied", "i say that is the question: whether tis nobler to sing")):
    piece = longest_copy(text, source)
    print(f"{name:<7} longest shared piece: {len(piece):>2} of {len(text)} characters: {piece!r}")
```

Running it prints:

```text
new     longest shared piece:  9 of 47 characters: 'the mind '
copied  longest shared piece: 42 of 54 characters: ' that is the question: whether tis nobler '
```

Always give the number together with the length of the generated text. In a longer text, long shared pieces also appear by chance. For comparison, you can measure how long the longest piece is that the *test* text shares with the training text: real, uncopied Shakespeare repeats himself, too.

## Real-life scenario

A company shows a customer a text generator that was trained on the customer's own support letters. The demo is excellent. What if somebody checks the output against the training letters? Two of the five demo texts are copies, including a real name and a phone number. The meeting ends early. A copy check of twenty lines, run the evening before, would have shown it. It would also have shown the cause: some letters appeared 300 times in the training data. Removing duplicates is now the first step of their pipeline.

## Common mistakes

- Showing the best sample and calling it typical.
- Ablations with a different number of steps or another seed.
- Comparing models without a counting baseline.
- General claims from one small text.
- A report in which nothing went wrong.

## Check yourself

1. Two models differ by 0.02, and the spread between seeds is 0.01. What do you write?
2. Why is the first sample more honest than the best one?
3. What if your model copies pieces of 150 characters? Which two causes do you check first?
4. Rewrite "my transformer understands Shakespeare" so that it is true.
