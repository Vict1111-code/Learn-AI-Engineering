import re
from itertools import zip_longest


def weight(sign):
    if sign == "":
        return 0
    if sign == "~":
        return -1
    return ord(sign) if sign.isalpha() else ord(sign) + 256


def sign(x, y):
    return (x > y) - (x < y)


def compare_part(a, b):
    """The version of the maker, or the revision."""
    while a or b:
        text_a, digits_a, a = re.match(r"(\D*)(\d*)(.*)", a, re.S).groups()
        text_b, digits_b, b = re.match(r"(\D*)(\d*)(.*)", b, re.S).groups()
        for x, y in zip_longest(text_a, text_b, fillvalue=""):
            if weight(x) != weight(y):
                return sign(weight(x), weight(y))
        if int(digits_a or 0) != int(digits_b or 0):
            return sign(int(digits_a or 0), int(digits_b or 0))
    return 0


def split(version):
    epoch, colon, rest = version.partition(":")
    if not colon:
        epoch, rest = "0", version
    maker, hyphen, revision = rest.rpartition("-")
    return (int(epoch), maker, revision) if hyphen else (int(epoch), rest, "")


def compare(a, b):
    """-1 if a is older than b, 0 if they are equal, 1 if a is newer. The rules of Debian."""
    epoch_a, maker_a, revision_a = split(a)
    epoch_b, maker_b, revision_b = split(b)
    return sign(epoch_a, epoch_b) or compare_part(maker_a, maker_b) or compare_part(revision_a, revision_b)


def needs_update(installed, fixed):
    """Is the installed version older than the repaired one?"""
    return compare(installed, fixed) < 0
