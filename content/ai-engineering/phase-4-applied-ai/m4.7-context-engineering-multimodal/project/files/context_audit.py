"""Audit the context-builder log of the Module 4.7 project.

Usage: python context_audit.py calls.jsonl [--min-hit-rate 0.5]

Each line of calls.jsonl describes one model call your assistant made:
  {"claim": "C-03", "budget": 32000, "reserve": 2000,
   "parts": [{"name": "system", "tokens": 900, "stable": true}, ...],   # in the order they were sent
   "cached_tokens": 0, "total_input_tokens": 12345}                     # from the provider's usage report

It checks that every call stayed within budget minus reserve, that all stable parts came before all changing parts,
that the first part never looks like a timestamp or request id, that the parts' token counts add up to the provider's
count within 10 percent, and that, after the first call for each claim, at least --min-hit-rate of input was cached.
Exit code 0 means every check passed. Only the standard library is used.
"""
import argparse
import json
import re
import sys
from collections import defaultdict

VOLATILE = re.compile(r"time|date|now|request[_-]?id|uuid|nonce", re.I)


def audit(calls, min_hit_rate):
    problems, by_claim = [], defaultdict(list)
    for i, c in enumerate(calls, 1):
        parts = c["parts"]
        used = sum(p["tokens"] for p in parts)
        space = c["budget"] - c["reserve"]
        if used > space:
            problems.append(f"call {i}: {used} tokens over the space of {space}")
        seen_changing = False
        for p in parts:
            if not p.get("stable"):
                seen_changing = True
            elif seen_changing:
                problems.append(f"call {i}: stable part {p['name']!r} comes after a changing part")
                break
        if parts and VOLATILE.search(parts[0]["name"]):
            problems.append(f"call {i}: first part {parts[0]['name']!r} looks like it changes on every call")
        total = c.get("total_input_tokens")
        if total and abs(total - used) > 0.1 * total:
            problems.append(f"call {i}: parts add up to {used} but the provider counted {total}")
        by_claim[c.get("claim", "?")].append(c)
    hit = [c["cached_tokens"] / c["total_input_tokens"] for cs in by_claim.values() for c in cs[1:]
           if c.get("total_input_tokens")]
    rate = sum(hit) / len(hit) if hit else 0.0
    if hit and rate < min_hit_rate:
        problems.append(f"cache hit rate after the first call per claim is {rate:.0%}, below {min_hit_rate:.0%}")
    return problems, rate


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log")
    ap.add_argument("--min-hit-rate", type=float, default=0.5)
    a = ap.parse_args(argv)
    with open(a.log) as f:
        calls = [json.loads(line) for line in f if line.strip()]
    problems, rate = audit(calls, a.min_hit_rate)
    print(f"{len(calls)} calls, cache hit rate after first call per claim: {rate:.0%}")
    for p in problems:
        print("FAIL", p)
    print(f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
