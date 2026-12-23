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
