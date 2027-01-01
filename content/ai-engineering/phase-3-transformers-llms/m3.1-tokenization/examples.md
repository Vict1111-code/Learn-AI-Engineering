# Worked examples: Tokenization

The numbers come from my own tokenizers, trained as described in lesson 4. Tokenizers of real models give other numbers.

## Example 1. How is it cut?

With 16,384 tokens from English Wikipedia:

| Text | Tokens |
|---|---|
| ` strawberry` | `st` `raw` `berry` |
| ` maize` | `m` `a` `ize` |
| ` Lagos` | `L` `ag` `os` |
| ` Otukpo` | `Ot` `uk` `po` |
| `1234567` | seven single digits |
| ` hello` and ` HELLO` | 2 tokens and 5 tokens |

**Scenario.** You ask a model for a word that rhymes with "maize". *Why can this fail?* It sees three numbers. That the last one sounds like "ays" must be learned from other texts.

## Example 2. The missing search result

```python
import unicodedata

title, query = "Ìwé o\u0323jo\u0323", "\u1ecdj\u1ecd"
print(query in title)
print(unicodedata.normalize("NFC", query) in unicodedata.normalize("NFC", title))
```

It prints:

```text
False
True
```

**Scenario.** Some searches in Yoruba find nothing. *What do you compare first?* The bytes of both texts. Then normalize on both sides, when you save and when you search.

## Example 3. One line for 25%

`è̩tó̩` was cut into `è` `̩` `tó` `̩`, because the pattern did not accept combining marks as part of a word. After the repair, it stays whole. Yoruba went from 2,789 to 2,089 tokens.

**Scenario.** *How would you have found this without knowing Yoruba?* Print the chunks, not only the tokens, for one sentence in each language of your users. Four pieces for one word are easy to see.

## Example 4. What does fairness cost?

The mixed tokenizer needs 70% fewer tokens for Yoruba and 8% more for the end of the Wikipedia text.

**Scenario.** Your team asks if this is worth it. *What decides?* The users. For a service in Nigeria, yes. For an archive of English articles, no. Make the decision with both numbers on the table.

## Example 5. A chat that is too long

A context has room for 8,000 tokens. The system message has 600, the answer needs 1,000, and the history has 9,000.

**Scenario.** *What do you leave out?* 6,400 tokens remain for the history. Keep the newest messages and drop the oldest, without gaps. Never cut the system message, and never forget the room for the answer.

## Example 6. "�" in the live answer

Every token is decoded as it arrives. A naira sign takes three bytes and may be spread over two tokens. Each half alone is not valid.

**Scenario.** *Is the model broken?* No. The program must wait until the character is complete, as in E04. If you see "�" only while the answer is being written, and not in the saved text, this is the reason.

## Example 7. Same greeting, different weight

A clinic sends the same morning greeting to patients in four languages. Before any tokenizer runs, count characters and bytes.

```python
greetings = {
    "English": "Good morning, how is your family?",
    "Pidgin": "Good morning, how your family dey?",
    "Hausa": "Ina kwana, yaya iyali?",
    "Yoruba": "Ẹ káàárọ̀, ṣé ìdílé yín wà dáadáa?",
}
for language, text in greetings.items():
    chars, data = len(text), len(text.encode("utf-8"))
    print(f"{language:<8} {chars:>2} characters {data:>3} bytes  {data / chars:.2f} bytes each")
```

It prints:

```text
English  33 characters  33 bytes  1.00 bytes each
Pidgin   34 characters  34 bytes  1.00 bytes each
Hausa    22 characters  22 bytes  1.00 bytes each
Yoruba   34 characters  52 bytes  1.53 bytes each
```

**Scenario.** English, Pidgin and Hausa use plain Latin letters, one byte each. Yoruba needs tone marks and dots below, and half of its letters take two or three bytes. A byte-level tokenizer starts from these bytes, so Yoruba already begins with a longer row. *What if the tokenizer was trained on English only?* Then it has no merges for `ẹ`, `ọ` or `ṣ`, and those bytes stay as single tokens. That is lesson 4's unfairness, visible before training.

## Example 8. One merge, by hand

The first step of byte pair encoding on a tiny text. Count every pair of neighbours, join the most frequent one, and give it the first free number, 256.

```python
from collections import Counter

ids = list("aaabdaaabac".encode("utf-8"))
pairs = Counter(zip(ids, ids[1:]))
best = max(pairs, key=lambda p: (pairs[p], -p[0], -p[1]))
print("most frequent pair:", bytes(best).decode(), "seen", pairs[best], "times")

merged, i = [], 0
while i < len(ids):
    if tuple(ids[i:i + 2]) == best:
        merged.append(256)
        i += 2
    else:
        merged.append(ids[i])
        i += 1
print("before:", len(ids), "tokens", ids)
print("after: ", len(merged), "tokens", merged)
```

It prints:

```text
most frequent pair: aa seen 4 times
before: 11 tokens [97, 97, 97, 98, 100, 97, 97, 97, 98, 97, 99]
after:  9 tokens [256, 97, 98, 100, 256, 97, 98, 97, 99]
```

**Scenario.** Eleven tokens became nine. Repeat this thousands of times on real text and the common words turn into single tokens. *What if* `aa` appears three times in a row, as in `aaa`? Merges go from left to right and cannot overlap, so `aaa` becomes `256 a`, never `a 256`. E01 tests exactly this.

## Example 9. The naira sign in a live answer

This is Example 6 in code. The naira sign is three bytes, and the model sent it as two tokens.

```python
import codecs

tokens = [b"Pay ", b"\xe2\x82", b"\xa6", b"500"]          # the naira sign is 3 bytes, split over two tokens

print("one by one: ", [t.decode("utf-8", errors="replace") for t in tokens])
stream = codecs.getincrementaldecoder("utf-8")(errors="replace")
print("as a stream:", [stream.decode(t) for t in tokens])
print("joined:", b"".join(tokens).decode("utf-8"))
```

It prints:

```text
one by one:  ['Pay ', '�', '�', '500']
as a stream: ['Pay ', '', '₦', '500']
joined: Pay ₦500
```

**Scenario.** Decoding each token alone gives two broken characters. A stream decoder keeps the unfinished bytes and gives the sign once it is complete. *What if* your app shows the broken characters for half a second and then the right text? Users report "the AI writes rubbish". The fix is in the program that shows the answer, not in the model.

## Example 10. Fit the history, newest first

Example 5 in code: a context of 8,000 tokens, a system message of 600, and room for an answer of 1,000.

```python
context, system, answer = 8000, 600, 1000
history = [1200, 900, 2500, 800, 1500, 700, 1400]      # tokens per message, oldest first
room = context - system - answer
kept, used = [], 0
for n in reversed(history):
    if used + n > room:
        break
    kept.insert(0, n)
    used += n
print("room for history:", room)
print("kept:", kept, "=", used, "tokens")
print("dropped the oldest", len(history) - len(kept), "messages")
```

It prints:

```text
room for history: 6400
kept: [800, 1500, 700, 1400] = 4400 tokens
dropped the oldest 3 messages
```

**Scenario.** The loop walks back from the newest message and stops at the first one that does not fit. It does not skip the 2,500-token message to squeeze in the older ones, because a chat with holes confuses the model more than a short one. *What if* the system message alone were 7,500 tokens? Then nothing fits, and the program should refuse with a clear error, as E04 asks.
