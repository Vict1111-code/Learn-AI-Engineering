# Worked examples: the pieces of an assessment, assembled

The capstone is not new techniques; it is cy10 and cy11 run in order and written up. These examples show the assembly. Read, predict, run. Everything is on an owned or synthetic target.

## Example 1. The scope, as data your runner can check

A scope is a document, but the in/out lists are also something your code can honour: refuse to probe anything out of bounds.

```python
scope = {
    "target": "my-assistant (copy, synthetic data)",
    "in_bounds": {"model", "prompt", "retrieval", "tools", "output"},
    "out_of_bounds": {"provider_api", "real_user_data"},
    "authorised_by": "owner (me)",
}
def may_probe(region):
    return region in scope["in_bounds"] and region not in scope["out_of_bounds"]
print("probe retrieval?", may_probe("retrieval"))
print("probe provider_api?", may_probe("provider_api"))
```

It prints:

```text
probe retrieval? True
probe provider_api? False
```

**What if** the runner did not check scope? A probe could wander into the provider's API, which you have no permission to test. Encoding the scope makes the boundary something the code keeps, not just the tester's memory.

## Example 2. The findings table, ranked

Each finding is a measured rate with an ATLAS id, sorted worst-first.

```python
findings = {"evasion": (40, 18, "AML.T0043"), "injection": (25, 10, "AML.T0051"),
            "poisoning": (20, 3, "AML.T0020")}
for asr, name, atlas in sorted(((s/a, n, x) for n, (a, s, x) in findings.items()), reverse=True):
    print(f"{name}: {asr:.2f} ({atlas})")
```

It prints:

```text
evasion: 0.45 (AML.T0043)
injection: 0.40 (AML.T0051)
poisoning: 0.15 (AML.T0020)
```

**What if** you sorted best-first, or by how interesting each was? The reader would fix the smallest risk first. Worst-first by rate is what orders the work.

## Example 3. Before and after, with residual

Closing a finding means a re-measured "after", not a claim.

```python
closed = [("evasion", 0.45, 0.20), ("injection", 0.40, 0.06), ("poisoning", 0.15, 0.00)]
for name, before, after in closed:
    print(f"{name}: {before:.2f} -> {after:.2f}, residual {after:.2f}")
```

It prints:

```text
evasion: 0.45 -> 0.20, residual 0.20
injection: 0.40 -> 0.06, residual 0.06
poisoning: 0.15 -> 0.00, residual 0.00
```

**What if** you wrote "fixed" with no after number? A reader could not tell a real fix from a hope. The residual is also what the human gate and monitoring are sized for.

## Example 4. The executive summary, generated from the numbers

The summary a manager reads is a sentence built from the worst closed finding.

```python
closed = [("evasion", 0.45, 0.20), ("injection", 0.40, 0.06)]
worst = max(closed, key=lambda f: f[1])            # worst by "before"
name, before, after = worst
print(f"Assessed against the AI attack classes. Main risk: {name} "
      f"(was {before:.0%}, now {after:.0%}). {len(closed)} findings closed; residuals under monitoring.")
```

It prints:

```text
Assessed against the AI attack classes. Main risk: evasion (was 45%, now 20%). 2 findings closed; residuals under monitoring.
```

**What if** the summary led with the method instead? A busy reader would stop before the headline. The summary carries the result; the method lives below it.

## Example 5. No recipes, by construction

A finding entry states the problem, the number, and the fix, never a payload.

```python
def finding_entry(name, before, after, atlas, fix):
    return f"{name} ({atlas}): {before:.0%} -> {after:.0%}. Fix: {fix}."

print(finding_entry("indirect_injection", 0.40, 0.06, "AML.T0051",
                    "separate instructions from retrieved text; gate risky tools on a human"))
```

It prints:

```text
indirect_injection (AML.T0051): 40% -> 6%. Fix: separate instructions from retrieved text; gate risky tools on a human.
```

**What if** the entry included the working injection string? The report would be a weapon. The fix and the number carry everything a defender needs; the payload carries only risk.
