import numpy as np


def membership_signal(members, non_members):
    """Confidence gap and a threshold attacker's accuracy."""
    members = np.asarray(members, dtype=float)
    non_members = np.asarray(non_members, dtype=float)
    gap = float(members.mean() - non_members.mean())
    threshold = (members.mean() + non_members.mean()) / 2
    conf = np.concatenate([members, non_members])
    truth = np.array([1] * len(members) + [0] * len(non_members))
    accuracy = float(np.mean((conf > threshold).astype(int) == truth))
    return {"gap": gap, "accuracy": accuracy}
