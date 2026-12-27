import torch


def chat_inputs(tokenizer, messages):
    raise NotImplementedError


def greedy_by_hand(model, input_ids, n):
    raise NotImplementedError


def generate_text(model, tokenizer, inputs, max_new_tokens, seed, **settings):
    raise NotImplementedError


def compare_settings(model, tokenizer, inputs, settings, seed=0, max_new_tokens=20):
    raise NotImplementedError
