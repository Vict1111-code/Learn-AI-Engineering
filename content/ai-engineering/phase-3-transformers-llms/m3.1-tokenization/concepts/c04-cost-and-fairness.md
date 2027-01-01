---
id: c04
title: "The price of a language: tokens, limits and fairness"
minutes: 60
---

## In plain words

A bus company charges by the seat, and some passengers have to buy two or three seats for the same trip. With language models, the seat is a token. A sentence in English may need 20 tokens, and the same sentence in Yoruba or Hausa may need 50 or more. Those users pay more, wait longer for the answer, and can fit less into the model's memory. Remember this: the tokenizer decides who pays how much, so measure it for the languages of your users.

## Concept

You pay for language models per token. The context limit is counted in tokens, and the waiting time grows with every token of the answer. So the tokenizer decides about money, memory and speed. And it does not treat everybody equally: a text in Yoruba can cost several times as many tokens as the same text in English. The users with the longer texts pay more, wait longer, and can show the model less. This lesson gives you real numbers, the reasons behind them, and what an engineer can do.

## Deep dive

**The same text, eleven languages.** The Universal Declaration of Human Rights exists in hundreds of languages with the same content. I trained a BPE with 16,384 tokens on English Wikipedia articles and counted:

| | Characters | Tokens | Compared with English |
|---|---|---|---|
| English | 12,317 | 3,803 | 1.0 |
| Nigerian Pidgin | 16,558 | 5,389 | 1.4 |
| Swahili | 11,390 | 6,082 | 1.6 |
| French | 13,575 | 6,172 | 1.6 |
| Igbo | 11,533 | 7,981 | 2.1 |
| Hausa | 15,333 | 8,049 | 2.1 |
| Chinese | 4,672 | 10,121 | 2.7 |
| Yoruba | 13,677 | 13,340 | 3.5 |
| Arabic | 9,329 | 15,309 | 4.0 |
| Amharic | 6,389 | 17,048 | 4.5 |
| Hindi | 13,161 | 31,435 | 8.3 |

My tokenizer is an extreme case, because it saw almost only English. The tokenizers of large models were trained on many languages, and their differences are smaller. But researchers have measured clear differences there, too. **So measure the model you use, with your own texts.** Do not take my numbers for it.

**Reason 1: the bytes.** Hindi needs three bytes per letter. If no merges exist for them, every letter costs three tokens.

**Reason 2: the training text.** The merges go to what is frequent. With 99% English, the vocabulary consists of English words.

**Reason 3: the pattern.** This one is easy to miss. The usual pattern defines a word as "a row of letters". A combining mark, such as the line below in `è̩`, does not count as a letter. So `è̩tó̩` is cut into four chunks *before* the training even begins, and no merge can ever join them again. I added the combining marks to the pattern, one line, and Yoruba became 25% shorter.

**What fairness costs.** I trained a second tokenizer of the same size and with the same amount of text, but with part of the English replaced by Hausa, Yoruba, Igbo and Pidgin. Then I counted the *second half* of the declaration, which it had not seen:

| Tokens, vocabulary 4,096 | English training | Mixed | Mixed, and marks in the pattern |
|---|---|---|---|
| Yoruba | 6,997 | 2,789 | **2,089** |
| Igbo | 4,691 | 1,839 | 1,850 |
| Hausa | 4,624 | 2,325 | 2,335 |
| Pidgin | 3,064 | 2,133 | 2,136 |

And the price: ordinary English Wikipedia text became 9% longer. One honest warning about these numbers: the second half of the declaration resembles the first in style and vocabulary. On newspaper text the gain would be smaller.

**What you can do as a user of ready-made models.** Count tokens for *all* languages of your users before you choose a model and set a price. Do not cut by characters. Give limits in tokens. Plan the budget with the most expensive language, not with English. And compare models on quality, too: fewer tokens are pleasant, but understanding matters more.

**Rules of thumb,** for English and typical models: about 4 characters or three quarters of a word per token. Use them for a first guess, and never for a limit in a program.

**Input and output have different prices.** Output tokens usually cost several times more, because they are calculated one after the other. Prices change often. Read them on the day, and keep them in a configuration file.

## Technical example

A small calculator with my measured factors. An assistant answers 10,000 questions a day, with 300 tokens of question and 200 tokens of answer in English. The prices are made up.

```python
FACTORS = {"English": 1.0, "Pidgin": 1.42, "Hausa": 2.12, "Yoruba": 3.51}     # from my English-trained tokenizer
IN, OUT = 1.0, 4.0                                                              # invented prices per million tokens
LIMIT = 8000                                                                    # context of an imaginary model

def monthly(factor, questions=10_000, tokens_in=300, tokens_out=200, days=30):
    return questions * days * (tokens_in * IN + tokens_out * OUT) * factor / 1e6

print(f"{'language':<10}{'price per month':>17}{'pages that fit':>17}{'seconds per answer':>21}")
for name, f in FACTORS.items():
    pages = LIMIT / (650 * f)                                                   # a page of about 500 English words
    seconds = 200 * f / 50                                                      # at 50 tokens per second
    print(f"{name:<10}{monthly(f):>17.0f}{pages:>17.1f}{seconds:>21.0f}")

mixed = {"English": 0.5, "Pidgin": 0.2, "Hausa": 0.2, "Yoruba": 0.1}
real = sum(share * monthly(FACTORS[name]) for name, share in mixed.items())
print(f"planned with English only: {monthly(1.0):.0f}, with the real users: {real:.0f} ({real / monthly(1.0) - 1:+.0%})")
```

Running it prints:

```text
language    price per month   pages that fit   seconds per answer
English                 330             12.3                    4
Pidgin                  469              8.7                    6
Hausa                   700              5.8                    8
Yoruba                 1158              3.5                   14
planned with English only: 330, with the real users: 514 (+56%)
```

The same service costs three and a half times as much for a Yoruba speaker, her documents fit only in small parts, and she waits 14 seconds instead of 4. Nobody decided this. It simply happened, because nobody measured it. And a budget that was planned with English alone is wrong by more than a half.

## Real-life scenario

A health organization offers an assistant by phone text in four Nigerian languages. In the pilot, the costs are fine. The pilot was in English. After the launch, the monthly budget is gone in twelve days, and Yoruba speakers complain that long answers are cut off in the middle of a sentence. What if they had counted tokens for the *same* twenty answers in all four languages? One afternoon of work. They now give the limit in tokens per language, choose a model with a better tokenizer for African languages, and report quality and cost for each language separately. The last point matters most: an average would have hidden the problem again.

## Common mistakes

- Budgets and limits based on English.
- Cutting texts by characters.
- One average for all languages.
- Taking somebody else's factors, mine included, instead of measuring your model.
- Choosing a model only by its price per token. Tokens of different models have different lengths.

## Check yourself

1. Model A costs 1 per million tokens, and model B 1.3. Your text has 1,000 tokens in A and 700 in B. Which one is cheaper?
2. Why did mixing languages help Pidgin less than Yoruba?
3. What if you add 5,000 tokens for Yoruba to the vocabulary of a *finished* model? What is missing?
4. Your product has users in five languages. Which three numbers do you report per language?
