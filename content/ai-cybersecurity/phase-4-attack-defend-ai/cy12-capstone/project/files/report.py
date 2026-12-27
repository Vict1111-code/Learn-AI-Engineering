"""Assemble the assessment report from measured numbers, on a synthetic target."""
from assess import may_probe, rank_findings, close_findings

SCOPE = {
    "target": "synthetic-assistant (copy, synthetic data)",
    "in_bounds": {"model", "prompt", "retrieval", "tools", "output"},
    "out_of_bounds": {"provider_api", "real_user_data"},
    "authorised_by": "owner (me)",
}


def exec_summary(closed):
    worst = max(closed, key=lambda f: f["before"])
    return (f"Assessed {SCOPE['target']} against the AI attack classes. "
            f"Main risk: {worst['name']} (was {worst['before']:.0%}, now {worst['after']:.0%}). "
            f"{len(closed)} findings closed; residuals under monitoring.")


def finding_entry(name, before, after, atlas, fix):
    return f"{name} ({atlas}): {before:.0%} -> {after:.0%}, residual {after:.0%}. Fix: {fix}."


def demo():
    print("== scope guard ==")
    print("probe retrieval?", may_probe("retrieval", SCOPE))
    print("probe provider_api?", may_probe("provider_api", SCOPE))

    print("\n== findings, ranked ==")
    raw = {"evasion": (40, 18, "AML.T0043"), "injection": (25, 10, "AML.T0051"),
           "poisoning": (20, 3, "AML.T0020")}
    for name, asr, atlas in rank_findings(raw):
        print(f"{name}: {asr:.2f} ({atlas})")

    print("\n== closed, before/after ==")
    closed = close_findings([("evasion", 0.45, 0.20), ("injection", 0.40, 0.06), ("poisoning", 0.15, 0.00)])
    for row in closed:
        print(f"{row['name']}: {row['before']:.2f} -> {row['after']:.2f} (residual {row['residual']:.2f})")

    print("\n== executive summary ==")
    print(exec_summary(closed))

    print("\n== a finding entry (no recipe) ==")
    print(finding_entry("injection", 0.40, 0.06, "AML.T0051",
                        "separate instructions from retrieved text; gate risky tools on a human"))


if __name__ == "__main__":
    demo()
