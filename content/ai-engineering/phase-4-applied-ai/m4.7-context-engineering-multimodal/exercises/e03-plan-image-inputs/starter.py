import math

TIERS = {"standard": (1568, 1568), "high": (2576, 4784)}


def image_tokens(w, h):
    raise NotImplementedError


def fit(w, h, tier):
    raise NotImplementedError


def crop(w, h, box):
    raise NotImplementedError


def plan(images, tier, budget):
    raise NotImplementedError


def cost(tokens, dollars_per_million):
    raise NotImplementedError
