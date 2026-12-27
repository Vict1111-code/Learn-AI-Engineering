import torch


@torch.no_grad()
def next_tokens(model, tokenizer, prompt, k=5):
    ids = tokenizer(prompt, return_tensors="pt").input_ids
    probs = model(ids).logits[0, -1].softmax(-1)
    top = probs.topk(k)
    return [(tokenizer.decode([int(i)]), float(p)) for p, i in zip(top.values, top.indices)]


@torch.no_grad()
def continuation_logprob(model, tokenizer, prompt, continuation):
    first = tokenizer(prompt).input_ids
    rest = tokenizer(continuation, add_special_tokens=False).input_ids
    if not rest:
        raise ValueError("the continuation has no tokens")
    ids = torch.tensor([first + rest])
    logp = model(ids).logits[0, :-1].log_softmax(-1)          # position j predicts token j + 1
    targets = ids[0, 1:]
    return float(logp.gather(1, targets[:, None])[len(first) - 1:].sum())


@torch.no_grad()
def attention_on_first(model, tokenizer, text, skip=4):
    ids = tokenizer(text, return_tensors="pt").input_ids
    attentions = model(ids, output_attentions=True).attentions
    return [float(a[0, :, skip:, 0].mean()) for a in attentions]
