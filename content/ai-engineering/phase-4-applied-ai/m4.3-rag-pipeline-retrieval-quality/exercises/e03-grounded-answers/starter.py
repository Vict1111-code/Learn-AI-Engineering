import re

REFUSAL = "I could not find this in our help articles."


def build_messages(question, passages):
    raise NotImplementedError


def split_sentences(answer):
    raise NotImplementedError


def check_answer(answer, n_sources):
    raise NotImplementedError


def sources_for_display(answer, passages):
    raise NotImplementedError
