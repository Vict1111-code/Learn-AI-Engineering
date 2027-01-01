import math
import re
from collections import Counter


def tokens(text):
    """Lowercase words and numbers."""
    raise NotImplementedError


def lcs_len(a, b):
    """Length of the longest common subsequence of two token lists."""
    raise NotImplementedError


def rouge_l(output, reference):
    """ROUGE-L F1, rounded to 4 places."""
    raise NotImplementedError


def bleu1(output, reference):
    """Clipped unigram precision times the brevity penalty, rounded to 4 places."""
    raise NotImplementedError


def disagreements(cases, high=0.7, low=0.3):
    """Case ids where ROUGE-L and the human verdict disagree."""
    raise NotImplementedError
