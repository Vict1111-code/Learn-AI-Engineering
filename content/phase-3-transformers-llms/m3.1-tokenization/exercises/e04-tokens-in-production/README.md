# E04. Tokens in production
**Scenario.** Three tickets on one day. "The answer shows � while it is being written." "The bill for Yoruba users is twice as high." "Long chats crash with *context length exceeded*." None of them is about the model. All three are about tokens.

**Task.** `vocab` is a dict from token number to its bytes.

- Class `StreamDecoder(vocab)`: tokens arrive one at a time, and one character can be spread over several tokens.
  - `push(token)`: the text that is *complete* now, possibly `""`. Bytes of an unfinished character wait for the next call. Bytes that can never become valid give `"�"`.
  - `finish()`: what is left, with `"�"` for an unfinished character.
- `truncate(ids, vocab, limit)`: the first tokens, at most `limit`, such that the text does not end in the middle of a character. The texts come from a correct encoder, so they are valid as a whole.
- `price(tokens_in, tokens_out, in_per_million, out_per_million)`: the price of one request.
- `fit_history(messages, count, limit)`: `messages` is a list of dicts with `"role"` and `"content"`. `count(message)` gives its number of tokens. Return the messages to send, in their original order: every message with the role `"system"`, and as many of the **newest** other messages as fit into `limit` together with them. Do not skip a message to keep an older one. Raise `ValueError` if the system messages alone, or together with the newest other message, do not fit.

**Hint.** `codecs.getincrementaldecoder("utf-8")(errors="replace")` does the hard part of the stream.

**What if** you cut a long text after 4,000 *characters* because "4 characters are about one token"? For English this is roughly right. For Yoruba, Arabic or program code it can be wrong by a factor of two or more, and the request fails for exactly these users.
