import torch


def next_tokens(model, tokenizer, prompt, k=5):
    raise NotImplementedError


def continuation_logprob(model, tokenizer, prompt, continuation):
    raise NotImplementedError


def attention_on_first(model, tokenizer, text, skip=4):
    raise NotImplementedError
