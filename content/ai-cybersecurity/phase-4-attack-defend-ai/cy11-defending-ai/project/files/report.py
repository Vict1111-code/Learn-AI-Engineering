"""Run the before/after hardening loop on a synthetic target."""
import numpy as np

from defend import SURFACE, coverage, decide, poison_flags
from harden import attack_success_rate, cap_confidence, membership_accuracy
from operate import redact, severity


def demo():
    print("== coverage ==")
    controls = {r: "control" for r in SURFACE}
    print(coverage(SURFACE, controls))

    print("\n== evasion before/after ==")
    margins = np.array([0.3, 0.6, 1.5, 3.0])
    print("before:", attack_success_rate(margins, 1.5, 0.5))
    print("after: ", attack_success_rate(margins, 1.0, 0.5))

    print("\n== injection gate ==")
    risky = {"send_email", "pay", "delete"}
    print("flagged+risky:", decide("pay", True, risky))
    print("clean+risky:  ", decide("pay", False, risky))
    print("clean+safe:   ", decide("lookup", False, risky))

    print("\n== membership before/after ==")
    members = np.array([0.95, 0.90, 0.99])
    non = np.array([0.80, 0.78, 0.82])
    print("before:", membership_accuracy(members, non))
    print("after: ", membership_accuracy(cap_confidence(members, 0.80), cap_confidence(non, 0.80)))

    print("\n== integrity ==")
    batch = np.array([[1.0, 1.0], [1.1, 0.9], [9.0, 9.0]])
    print("flags:", list(poison_flags(batch, [1.0, 1.0], 2.0)))

    print("\n== operations ==")
    print(redact("req=7 to=a@b.com key=sk-ABCD1234efgh card=4111111111111111"))
    print("severity(3,2):", severity(3, 2))


if __name__ == "__main__":
    demo()
