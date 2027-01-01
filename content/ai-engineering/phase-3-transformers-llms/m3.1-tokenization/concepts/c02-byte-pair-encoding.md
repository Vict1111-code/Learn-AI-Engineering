---
id: c02
title: "Byte pair encoding: a vocabulary that grows by itself"
minutes: 60
---

## In plain words

Think of a market trader who writes the same long words in the sales book every day. After a week, the trader invents short signs for the words written most often: one sign for "tomatoes", one for "pepper". Byte pair encoding does the same with text. It looks for the two pieces that stand side by side most often, gives them one new sign, and repeats this thousands of times. Common words end up as one sign, and rare words are spelled from smaller signs. Remember this: the vocabulary is built from what appears often in the training text.

## Concept

How do you find good parts of words without a linguist, for every language and for program code as well? The idea of **byte pair encoding (BPE)** fits into one sentence: *find the pair of neighbours that occurs most often, make it a new token, and repeat.* After some hundred rounds, frequent syllables appear. After some thousand, whole words. The method was invented for compressing data, and that is a good way to think of it: the tokenizer is a compressor that has learned what your text usually looks like.

## Deep dive

**Training, step by step.** Start with bytes, 256 tokens. Count all neighbouring pairs. Join the most frequent one everywhere and give it number 256. Count again, because the counts have changed. The next pair becomes 257. Stop at the size you want. The result is just an ordered list of pairs, the **merges**. That is the whole tokenizer.

**Merges build on merges.** `t + h` becomes `th`, then `th + e` becomes `the`, then `space + the`. Long tokens grow out of short ones.

**Encoding a new text.** Take its bytes and apply the merges **in the order in which they were learned**. The order matters: another one gives another cut, and the model was trained with only one.

**Decoding is easy.** Every token stands for a fixed sequence of bytes. Put them together and read them as UTF-8. It works for every text, including those with characters the tokenizer has never seen.

**Cut first, then learn.** If you count pairs over the whole text, the tokenizer learns pieces such as `". The"`, across borders. So the text is first cut into chunks by a pattern: words with the space before them, digits, punctuation, white space. Merges stay inside a chunk. This is a small decision with large consequences, as you will see in lesson 4.

**The space belongs to the word that follows.** `" maize"` and `"maize"` are different tokens. This saves one token per word. It also means that a word at the beginning of a text looks different from the same word in the middle.

**How large should the vocabulary be?** More tokens make the texts shorter, so the model reads faster and sees more context. But each token needs a row in the embedding table and in the output layer, and rare tokens are trained rarely. Model families have moved from about 50,000 to 100,000 and more. For your small models in the next modules, a few thousand are plenty.

**How much does it help?** In my run on two million words of Wikipedia, an English document of 12,317 characters became 5,507 tokens with a vocabulary of 1,024, then 4,383 with 4,096, and 3,803 with 16,384. The first thousand merges bring the most. After that, four times as many tokens bring less and less.

**Make it fast.** The simple version counts everything again after every merge. A good one counts each different chunk once, together with its number, remembers which chunks contain which pair, and updates only those. My training of 16,128 merges on 11 MB of text took about 5 seconds in plain Python. The simple version starts from the beginning for every merge, which is thousands of times more work.

**Equal counts need a rule.** Otherwise two runs on the same data can give two tokenizers. Write the rule down.

## Technical example

A complete BPE on one paragraph. Watch how the vocabulary grows, and what happens to a word it has never seen.

```python
from collections import Counter

text = ("the farmer sells maize at the market. the market is near the river. "
        "the farmers near the river sell maize and rice. rice is sold at the market. ") * 5

def join(ids, pair, new):
    out, i = [], 0
    while i < len(ids):
        if i + 1 < len(ids) and (ids[i], ids[i + 1]) == pair:
            out.append(new)
            i += 2
        else:
            out.append(ids[i])
            i += 1
    return out

ids, merges, vocab = list(text.encode()), [], {i: bytes([i]) for i in range(256)}
print("tokens at the start:", len(ids))
for new in range(256, 296):
    counts = Counter(zip(ids, ids[1:]))
    pair = min(counts, key=lambda p: (-counts[p], p))
    ids = join(ids, pair, new)
    merges.append(pair)
    vocab[new] = vocab[pair[0]] + vocab[pair[1]]
    if new in (256, 257, 258, 265, 275, 295):
        print(f"merge {new - 255:>2}: {vocab[new].decode()!r:<14} {len(ids)} tokens left")

def encode(s):
    out = list(s.encode())
    for i, pair in enumerate(merges):                       # in the order in which they were learned
        out = join(out, pair, 256 + i)
    return out

for word in ("the market", "supermarket", "ọjà"):
    pieces = [vocab[i] for i in encode(word)]
    print(f"{word!r}: {len(pieces)} tokens", [p.decode() if p.isascii() else p.hex() for p in pieces])
    assert b"".join(pieces).decode() == word
```

Running it prints:

```text
tokens at the start: 720
merge  1: 'e '           670 tokens left
merge  2: 'ar'           635 tokens left
merge  3: 'he '          600 tokens left
merge 10: 'ket'          441 tokens left
merge 20: 'far'          326 tokens left
merge 40: ' maize '      142 tokens left
'the market': 3 tokens ['the ', 'mar', 'ket']
'supermarket': 6 tokens ['s', 'u', 'p', 'er', 'mar', 'ket']
'ọjà': 6 tokens ['e1', 'bb', '8d', 'j', 'c3', 'a0']
```

With 40 merges, the text is only a fifth as long. (It repeats itself a lot, so do not expect this from real text.) "Supermarket" was never seen, and it still works: the end is known, the beginning is put together from small pieces. The Yoruba word for market falls apart into single bytes, because the training text contained no Yoruba at all. It comes back correctly, but it costs the model six steps instead of one.

## Real-life scenario

A company trains a model for medical reports. They take a ready-made general tokenizer. "Paracetamol" becomes four tokens, and "hypertension" three. What if they had trained their own tokenizer on their texts? Their reports would be about a quarter shorter, so more of a patient's history would fit into the context. But then they cannot use any pretrained model, because its vocabulary is different. They decide against it, and rightly: the knowledge in the pretrained model is worth more than shorter texts. The choice of the tokenizer is made once, at the very beginning, and then it can hardly be changed.

## Common mistakes

- Applying the merges in the order of the text instead of the order of learning.
- Training the tokenizer on other text than the model.
- No rule for equal counts.
- Changing the vocabulary of a trained model.
- Believing that tokens are syllables or meaningful parts of words. Sometimes they are, often not.

## Check yourself

1. Do three merges by hand for `banana bandana`. Use letters instead of bytes.
2. Why can BPE never meet an unknown character?
3. What if you double the vocabulary of your small model from 4,096 to 8,192? Name one gain and one cost.
4. Why does the word `Market` at the beginning of a sentence have other tokens than ` market` in the middle?
