---
id: c01
title: "Text is bytes: what a model really reads"
minutes: 50
---

## In plain words

A model cannot read letters, just as a till in a shop cannot read the name of a product. The till reads a barcode: a row of numbers. A computer stores every letter as a small row of numbers too, called bytes. An English letter takes one byte, but the naira sign or a Yoruba letter with a dot takes two or three. Two letters that look the same on the screen can even have different rows of numbers behind them. Remember this: the model reads the numbers, never the look of the letters.

## Concept

A language model has never seen a letter. It sees numbers. The program that turns your text into these numbers, and the answer back into text, is the **tokenizer**. It is not part of the network, it is trained separately, and it is responsible for a surprising number of strange behaviours: wrong letter counts, poor arithmetic, high prices for some languages. To understand it, you must first know how a computer stores text at all. The answer is: as **bytes**, and not always in the way you expect.

## Deep dive

**Unicode gives every character a number.** `A` is 65, `₦` is 8,358, `🙂` is 128,578. There are more than 150,000 of them, and new ones are added.

**UTF-8 stores the number in one to four bytes.** English letters, digits and common punctuation take 1 byte. Accented letters, Arabic and Cyrillic take 2. `₦`, Hindi, Chinese and most African letters with special marks take 3. Emojis take 4. So "one character is one byte" is true for English and for hardly anybody else.

**Not every sequence of bytes is a text.** If you cut a text in the middle of a character, the rest is broken, and programs show "�". Whenever you see this sign, somebody has cut or joined bytes at the wrong place.

**The same letter can be written in two ways.** The Yoruba `ọ` can be *one* character, or an `o` followed by an invisible "dot below". On the screen they are identical. For a computer they are different, and so are the tokens. **Normalization** makes them equal: `unicodedata.normalize("NFC", text)` joins what can be joined, and `"NFD"` takes everything apart. Not every combination has a joined form, so even after NFC, some marks remain separate. Choose one form, and use it for training, for search and for every input.

**Three ways to cut a text.**

- **Characters or bytes:** a tiny vocabulary, and nothing is ever unknown. But the texts become very long, and attention gets expensive with the length.
- **Words:** short texts, but a huge vocabulary, and every new name is unknown.
- **Parts of words:** frequent words stay whole, and rare ones are put together from pieces. Nothing is unknown, because in the worst case the pieces are single bytes. All large language models work like this.

**Reversible, please.** Older tools changed everything to lower case and removed accents. That destroys information: in Yoruba, `ọkọ́` (hoe), `ọkọ` (husband) and `ọkọ̀` (vehicle) differ only in their marks. A modern tokenizer gives back exactly the text it received.

**The vocabulary is a part of the model.** The number 5,012 means something only together with *this* tokenizer. If you load a model with the wrong one, nothing crashes. The model reads nonsense and answers with nonsense.

## Technical example

The same small facts, checked by the computer.

```python
import unicodedata

for text in ("maize", "₦5,000", "ọjọ́", "مرحبا", "你好", "🙂"):
    print(f"{text!r:<10} {len(text)} characters, {len(text.encode('utf-8')):>2} bytes")

joined, apart = "\u1ecdj\u1ecd", "o\u0323jo\u0323"              # both look like the Yoruba word for "day", without its tone mark
print("equal on the screen, equal for Python:", joined == apart, [len(joined), len(apart)])
print("after NFC:", unicodedata.normalize("NFC", joined) == unicodedata.normalize("NFC", apart))
stays = unicodedata.normalize("NFC", "e\u0329")                 # e with a small vertical line below: there is no joined form
print("some marks stay separate:", [unicodedata.name(c) for c in stays])

data = "₦5".encode("utf-8")
print("cut after 2 bytes:", repr(data[:2].decode("utf-8", errors="replace")))
```

Running it prints:

```text
'maize'    5 characters,  5 bytes
'₦5,000'   6 characters,  8 bytes
'ọjọ́'     4 characters,  9 bytes
'مرحبا'    5 characters, 10 bytes
'你好'       2 characters,  6 bytes
'🙂'        1 characters,  4 bytes
equal on the screen, equal for Python: False [3, 5]
after NFC: True
some marks stay separate: ['LATIN SMALL LETTER E', 'COMBINING VERTICAL LINE BELOW']
cut after 2 bytes: '�'
```

Look at line 7: two texts that no human can tell apart are not equal. If your search compares such words, it finds nothing and reports no error. Line 9 shows why normalization alone is not the whole answer: some marks have no joined form at all, and are always a character of their own.

## Real-life scenario

A library in Ibadan builds a search for Yoruba books. Half of the titles are never found. The developer checks the database: the titles are there. What if he compares the *bytes* of a search word with those of a title? The keyboard of the visitors writes `ọ` as one character. The scanning company stored it as two. They look the same in every window he has open. One line of normalization, on both sides, repairs a problem that had been called "poor AI quality" for four months.

## Common mistakes

- Counting characters and calling it bytes or tokens.
- Cutting a text at a fixed number of bytes.
- Comparing or indexing text without normalization.
- Removing accents "to make it simpler".
- Loading a model with a different tokenizer.

## Check yourself

1. How many bytes has `₦100`? And how many characters?
2. Where does "�" come from, and who made the mistake?
3. What if you train a tokenizer on NFC text, and your users type NFD?
4. Why is a vocabulary of whole words a problem for names and for languages that join words together?
