import torch


def chat_inputs(tokenizer, messages):
    enc = tokenizer.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt", return_dict=True)
    return {"input_ids": enc["input_ids"], "attention_mask": enc["attention_mask"]}


@torch.no_grad()
def greedy_by_hand(model, input_ids, n):
    ids = input_ids
    for _ in range(n):
        nxt = model(ids).logits[:, -1].argmax(-1, keepdim=True)
        ids = torch.cat([ids, nxt], dim=1)
    return ids


@torch.no_grad()
def generate_text(model, tokenizer, inputs, max_new_tokens, seed, **settings):
    torch.manual_seed(seed)
    out = model.generate(**inputs, max_new_tokens=max_new_tokens, pad_token_id=tokenizer.pad_token_id, **settings)
    return tokenizer.decode(out[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True)


def compare_settings(model, tokenizer, inputs, settings, seed=0, max_new_tokens=20):
    return {name: generate_text(model, tokenizer, inputs, max_new_tokens, seed, **kw) for name, kw in settings.items()}
