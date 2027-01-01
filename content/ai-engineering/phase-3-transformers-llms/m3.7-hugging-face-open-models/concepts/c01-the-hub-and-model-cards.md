---
id: c01
title: "The Hub: models, model cards and licences"
minutes: 50
---

## In plain words

The Hugging Face Hub is like a huge market where people leave machines for others to take home. Each stall has a label: what the machine does, how big it is, who made it, and the rules for using it. A careful buyer reads the label and the rules before carrying a heavy machine home, not after. A model card and a config file are that label. Remember: read the card, the licence and the config before you download the weights.

## Concept

You have built a GPT from nothing. Most of the time, you will start from a model somebody else trained on trillions of tokens. The place where most open models live is the **Hugging Face Hub**: hundreds of thousands of models and datasets, each in a Git repository with its weights, its configuration, its tokenizer and a description. Before you use any of them, you read two things: what the model is, and whether you are allowed to use it the way you plan.

## Deep dive

**What is in a model repository?**

- `config.json`: the shape of the model. Layers, width, heads, vocabulary, context length. In E03 you calculate the exact number of parameters from it.
- `*.safetensors`: the weights. The safetensors format holds only numbers. Older repositories use pickle files (`.bin`), which can run code when they are opened. Prefer safetensors, and never open pickle files from people you do not trust.
- `tokenizer.json`, `tokenizer_config.json`: the tokenizer, and usually the **chat template** (lesson 3).
- `generation_config.json`: default settings for `generate`. They can change your results without a word (lesson 4).
- `README.md`: the **model card**.

**The model card.** It is a Markdown file with a header in YAML at the top. The Hub documentation lists, among other fields, the licence, the training datasets, the `base_model` a fine-tune was made from, and the `pipeline_tag` for the task. Below the header: what the model is for, how it was trained, how it was evaluated, and what it cannot do. Read the limitations section before the benchmark table.

**Licences.** Open weights are not the same as "do what you want":

- **Permissive** licences such as Apache 2.0 or MIT allow commercial use, with conditions such as keeping the licence notice.
- **Non-commercial** licences such as CC BY-NC forbid it.
- Several large model families have **their own licence**, with rules on use, size of company, or naming. Read them in full, and ask someone who knows the law if a product depends on it.

E03 gives a first answer, never the final one.

**Pin a revision.** A repository can change: new weights, a fixed chat template, another licence. Every download names a revision, a commit hash. Write it down, and pass it as `revision=` when you load. Then the numbers in your report can be reproduced next year.

**Datasets live there too.** The same Hub hosts datasets, and the `datasets` library loads them with one line. Check their licences and cards in the same way, and remember Module 3.4: a test set that is also in the training data says little.

**Remote code.** Some repositories need `trust_remote_code=True`, which runs Python files from the repository on your computer. Read those files first, or pin a revision you have read.

## Technical example

The two models of this module, read from the Hub without downloading their weights.

```python
# Needs the internet: reads two model pages on the Hugging Face Hub (no weights are downloaded).
from huggingface_hub import model_info

for repo, revision in [("HuggingFaceTB/SmolLM2-135M-Instruct", "12fd25f77366fa6b3b4b768ec3050bf629380bac"),
                       ("Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775")]:
    info = model_info(repo, revision=revision, files_metadata=True)
    card = info.card_data
    weights = sum(f.size for f in info.siblings if f.rfilename.endswith(".safetensors"))
    print(repo)
    print(f"  license: {card.license}, base model: {card.base_model}, task: {info.pipeline_tag}")
    print(f"  weights: {weights / 1e6:.0f} MB in {sum(f.rfilename.endswith('.safetensors') for f in info.siblings)} safetensors file(s)")
    print(f"  files: {sorted(f.rfilename for f in info.siblings if not f.rfilename.endswith('.safetensors'))[:6]}")
```

It prints:

```text
HuggingFaceTB/SmolLM2-135M-Instruct
  license: apache-2.0, base model: ['HuggingFaceTB/SmolLM2-135M'], task: text-generation
  weights: 269 MB in 1 safetensors file(s)
  files: ['.gitattributes', 'README.md', 'all_results.json', 'config.json', 'eval_results.json', 'generation_config.json']
Qwen/Qwen2.5-0.5B-Instruct
  license: apache-2.0, base model: Qwen/Qwen2.5-0.5B, task: text-generation
  weights: 988 MB in 1 safetensors file(s)
  files: ['.gitattributes', 'LICENSE', 'README.md', 'config.json', 'generation_config.json', 'merges.txt']
```

Both are Apache 2.0. Both name their base model, the pretrained model that was fine-tuned into a chat model. The weights take 269 and 988 MB in bf16, which tells you the size of the download before you start it. Qwen ships its licence as a separate file, and the card links to it.

## Real-life scenario

A startup builds a customer-support product on an open model it found in a list of "best small models". Three months later, a lawyer reviewing a contract with a bank asks for the licence. It is non-commercial, which was written in the card's header all along. What if someone had run a two-minute check on the header on the first day? The team would have picked one of the many permissive models of the same size, before building anything on top of it. Now they retrain their fine-tune on another base model, and run every test again.

## Common mistakes

- Choosing a model by its benchmark score without reading its card.
- Treating "open weights" as "no conditions".
- Not pinning a revision, so that a report cannot be reproduced.
- Opening pickle weights or remote code from unknown authors.
- Using a fine-tune without checking the licence of its base model.

## Check yourself

1. Which file tells you the number of layers, and which one the licence?
2. Why is a safetensors file safer to open than a pickle file?
3. What if the licence field says `other`? What do you do next?
4. Why write down a revision hash in a report?
