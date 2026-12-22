import numpy as np


def build_tree(X, y, max_depth: int, min_samples_leaf: int = 1) -> dict:
    raise NotImplementedError


def predict_tree(tree: dict, X):
    raise NotImplementedError
