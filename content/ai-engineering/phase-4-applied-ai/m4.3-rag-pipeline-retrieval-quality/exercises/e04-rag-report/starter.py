import re

STOP = {"the", "a", "an", "to", "of", "and", "or", "is", "are", "can", "be", "in", "for", "it", "your", "you",
        "up", "on", "with", "we", "our", "will", "this", "that", "at", "by", "from", "if", "as", "do", "does"}


def content_words(text):
    raise NotImplementedError


def support(sentence, passages_text):
    raise NotImplementedError


def faithfulness(result, texts, threshold=0.6):
    raise NotImplementedError


def context_recall(row, result):
    raise NotImplementedError


def report(golden, results, texts, threshold=0.6):
    raise NotImplementedError
