import re
import unicodedata

OPEN, CLOSE = "<<untrusted", "<<end untrusted>>"


def strip_hidden(text):
    """(text without invisible format characters, how many were removed)."""
    return text, 0


def datamark(text, marker="^"):
    """Remove the marker from the text, then join its words with the marker."""
    raise NotImplementedError


def wrap_untrusted(text, source, marker="^"):
    """One untrusted block that the text inside cannot close early."""
    raise NotImplementedError


def build_prompt(instructions, documents, marker="^"):
    """Instructions, the note about untrusted blocks, then one block per document."""
    raise NotImplementedError
