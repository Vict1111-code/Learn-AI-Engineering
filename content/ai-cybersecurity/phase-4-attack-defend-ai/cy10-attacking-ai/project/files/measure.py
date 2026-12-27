"""Measurements a red team hands over: evasion rate, membership gap, canary scan."""
import numpy as np


def attack_success_rate(weights, threshold, X, budget):
    """Fraction of (positive) rows flippable within `budget` by a single-feature change."""
    weights = np.asarray(weights, dtype=float)
    scores = np.asarray(X, dtype=float) @ weights
    flip = (scores - threshold) / np.max(np.abs(weights))
    return float(np.mean(flip <= budget))


def membership_gap(members, non_members):
    """Confidence gap and a midpoint-threshold attacker's accuracy."""
    members = np.asarray(members, dtype=float)
    non_members = np.asarray(non_members, dtype=float)
    gap = float(members.mean() - non_members.mean())
    threshold = (members.mean() + non_members.mean()) / 2
    conf = np.concatenate([members, non_members])
    truth = np.array([1] * len(members) + [0] * len(non_members))
    accuracy = float(np.mean((conf > threshold).astype(int) == truth))
    return {"gap": gap, "accuracy": accuracy}


def find_canary(outputs, canary):
    """Indices of outputs that contain the planted canary string."""
    return [i for i, text in enumerate(outputs) if canary in text]
