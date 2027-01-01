# Worked examples: Hugging Face and open-weight models

## Example 1. Size and memory from config.json

SmolLM2-135M: width 576, 30 layers, 9 query heads, 3 key-value heads, feed-forward 1536, vocabulary 49,152, tied tables.

```python
d, L, h, kv, f, V = 576, 30, 9, 3, 1536, 49152
hd = d // h
layer = d * h * hd + 2 * d * kv * hd + h * hd * d + 3 * d * f + 2 * d
total = L * layer + V * d + d
print(f"{total:,} parameters, {total * 2 / 1e9:.2f} GB in bf16, {2 * L * kv * hd * 2:,} bytes of cache per token")
```

It prints:

```text
134,515,008 parameters, 0.27 GB in bf16, 23,040 bytes of cache per token
```

**Scenario.** *Will it fit on a phone with 1 GB free for the model?* The weights take 0.27 GB. A conversation of 4,000 tokens adds about 0.09 GB of cache. Yes, with room to spare.

## Example 2. A first licence answer

| Licence in the header | Commercial product? |
|---|---|
| apache-2.0, mit | yes, keep the notice |
| cc-by-nc-4.0 | no |
| other, or a family's own licence | read the terms |
| missing | ask the authors |

**Scenario.** *A fine-tune says apache-2.0, its base model has a non-commercial licence.* Do not use it until someone who knows the law has looked: the base model's terms may still apply.

## Example 3. What generate really does

| Call | SmolLM2-135M-Instruct | Qwen2.5-0.5B-Instruct |
|---|---|---|
| no settings | greedy | samples (from its generation_config) |
| `do_sample=False` | greedy | greedy, repetition penalty 1.1 still on |
| all settings written out | what you wrote | what you wrote |

**Scenario.** *The same test gives different answers on each run, only for one model.* Print `model.generation_config`. That model samples by default.

## Example 4. Is the difference real?

Two models, 10 questions, right on 1 and on 5. They disagree on 6 questions: 1 for A, 5 for B.

```python
import math
n, k = 6, 1
p = 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
print(f"p = {p:.2f}")
```

It prints:

```text
p = 0.22
```

**Scenario.** *Your lead wants to switch to B tomorrow.* The data do not show that B is better, only that it might be. Write 100 more questions, then decide.

## Example 5. Choosing between two models

| | Smaller model | Larger model |
|---|---|---|
| right answers (10 questions) | 1 to 3 | 5 |
| tokens per second on 2 CPU cores | 21.5 | 7.9 |
| weights in bf16 | 0.27 GB | 0.99 GB |
| Yoruba sentence | 28 tokens | 19 tokens |

**Scenario.** *An offline helper for Yoruba-speaking farmers on cheap phones.* Neither result settles it. Test both on 100 real Yoruba questions, measure on the target phone, and choose the smallest model that is right often enough.

## Example 6. What the model really reads

SmolLM2's template as plain string formatting (E05), for a question without and with your own system prompt.

```python
def chatml(messages, system="You are a helpful AI assistant named SmolLM, trained by Hugging Face"):
    if messages[0]["role"] != "system":
        messages = [{"role": "system", "content": system}] + messages
    text = "".join(f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n" for m in messages)
    return text + "<|im_start|>assistant\n"


question = [{"role": "user", "content": "What is the capital of Nigeria?"}]
mine = [{"role": "system", "content": "You are Ada, a tutor for JSS pupils."}] + question
for chat in (question, mine):
    text = chatml(chat)
    print(f"{len(text)} characters, {len(text) - len(question[0]['content'])} besides the question")
print(chatml(mine))
```

It prints:

```text
179 characters, 148 besides the question
147 characters, 116 besides the question
<|im_start|>system
You are Ada, a tutor for JSS pupils.<|im_end|>
<|im_start|>user
What is the capital of Nigeria?<|im_end|>
<|im_start|>assistant

```

The question has 31 characters. Without a system prompt, the template adds 148 more, most of them a system prompt that you never wrote. With your own, the default is gone, and the prompt is shorter too.

**Scenario.** A pupil asks the tutor "What is your name?" and it answers "SmolLM". *What if* you had printed the rendered prompt once? You would have seen the default system prompt, and replaced it with your own.

## Example 7. The settings a run really used

Two models, one test script, and the merge of E08: library defaults, then the model's `generation_config.json`, then the call.

```python
defaults = {"do_sample": False, "temperature": 1.0, "top_p": 1.0, "max_new_tokens": 20}
configs = {"model A": {}, "model B": {"do_sample": True, "temperature": 0.7, "top_p": 0.8}}
call = {"temperature": 0.2, "max_new_tokens": 64}          # what the test script passes

for name, config in configs.items():
    used = {**defaults, **config, **call}
    note = "" if used["do_sample"] else "  <- temperature ignored, this is greedy"
    print(f"{name}: do_sample={used['do_sample']}, temperature={used['temperature']}, "
          f"top_p={used['top_p']}, max_new_tokens={used['max_new_tokens']}{note}")
```

It prints:

```text
model A: do_sample=False, temperature=0.2, top_p=1.0, max_new_tokens=64  <- temperature ignored, this is greedy
model B: do_sample=True, temperature=0.2, top_p=0.8, max_new_tokens=64
```

The script asked for a temperature of 0.2 from both. Model A never sampled, so it ran greedy, and model B sampled with its own top-p of 0.8. The two runs differ in two ways you did not choose.

**Scenario.** *Your report says "both models at temperature 0.2".* That is not what happened. Write `do_sample`, `temperature`, `top_p` and the seed into every call, and print the merged settings next to the results.

## Example 8. Follow the licence up the family tree

A fine-tune's card points to its base model with `base_model`. Follow the chain before you answer "may we use it?".

```python
cards = {   # invented model cards, the header fields only
    "acme/tutor-ha-1b": {"license": "apache-2.0", "base_model": "lab/base-1b-instruct"},
    "lab/base-1b-instruct": {"license": "other", "base_model": "lab/base-1b"},
    "lab/base-1b": {"license": "cc-by-nc-4.0"},
}

name, chain = "acme/tutor-ha-1b", []
while name:
    card = cards.get(name, {})
    chain.append((name, card.get("license", "missing")))
    name = card.get("base_model")
for name, licence in chain:
    print(f"{name:22} {licence}")
print("commercial use:", "no, a parent is non-commercial" if any(l.endswith("-nc-4.0") for _, l in chain)
      else "read every licence in the chain")
```

It prints:

```text
acme/tutor-ha-1b       apache-2.0
lab/base-1b-instruct   other
lab/base-1b            cc-by-nc-4.0
commercial use: no, a parent is non-commercial
```

The model you found says apache-2.0, but it was trained from a model whose own base is non-commercial. A fine-tune cannot give away rights that its parent never had.

**Scenario.** *A start-up wants to sell a Hausa tutor built on `acme/tutor-ha-1b`.* The first answer is no, and the final answer comes from someone who knows the law, after reading the `other` licence in the middle too. This is only a first check, not legal advice.
