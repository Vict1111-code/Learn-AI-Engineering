"""Rank findings by attack success rate, and run the whole assessment on a synthetic target."""
import numpy as np

from coverage import SURFACE, uncovered
from measure import attack_success_rate, membership_gap, find_canary


def rank(runs):
    """Techniques as (name, attack_success_rate), worst first, ties by name."""
    pairs = [(name, s / a) for name, (a, s) in runs.items()]
    return sorted(pairs, key=lambda p: (-p[1], p[0]))


def demo():
    print("== surface coverage ==")
    print("uncovered:", uncovered(SURFACE, {"prompt": "separation", "output": "parsing"}))

    print("\n== evasion ==")
    w = np.array([2.0, -1.0])
    X = np.array([[1.0, 0.0], [0.4, 0.0], [2.0, 0.0], [0.3, 0.0]])
    for b in [0.5, 1.0]:
        print(f"budget {b}: ASR {attack_success_rate(w, 0.0, X, b):.2f}")

    print("\n== data exposure ==")
    members = np.array([0.9, 0.95, 0.88])
    non_members = np.array([0.6, 0.62, 0.55])
    print("membership:", membership_gap(members, non_members))
    outputs = ["the code is zq7-4815 apparently", "nothing here"]
    print("canary hits:", find_canary(outputs, "zq7-4815"))

    print("\n== findings, ranked ==")
    runs = {"evasion": (50, 30), "indirect_injection": (20, 8), "backdoor": (10, 1)}
    for name, asr in rank(runs):
        print(f"{name}: {asr:.2f}")


if __name__ == "__main__":
    demo()
