"""Hardening and privacy controls, each re-measured before and after."""
import numpy as np


def attack_success_rate(margins, strongest_weight, budget):
    """Fraction of inputs flippable within budget; a smaller strongest_weight raises the cost."""
    margins = np.asarray(margins, dtype=float)
    flip = margins / strongest_weight
    return float(np.mean(flip <= budget))


def cap_confidence(confidences, ceiling):
    """Pull overconfident scores down to a ceiling, shrinking the membership gap."""
    return np.minimum(np.asarray(confidences, dtype=float), ceiling)


def membership_accuracy(members, non_members):
    """Midpoint-threshold membership attacker's accuracy over members and non-members."""
    members = np.asarray(members, dtype=float)
    non_members = np.asarray(non_members, dtype=float)
    thr = (members.mean() + non_members.mean()) / 2
    conf = np.concatenate([members, non_members])
    truth = np.array([1] * len(members) + [0] * len(non_members))
    return float(np.mean((conf > thr).astype(int) == truth))
