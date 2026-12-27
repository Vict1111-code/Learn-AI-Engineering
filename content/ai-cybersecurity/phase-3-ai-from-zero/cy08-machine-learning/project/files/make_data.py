#!/usr/bin/env python3
"""Create logins.csv: a small, synthetic, labelled dataset for the cy08 project.

Nothing here is real. Normal logins cluster at ordinary hours and modest sizes;
suspicious ones (rare) tend to odd hours and large transfers, with enough overlap
that no perfect rule exists. Run: python3 make_data.py
"""
import csv
import random


def make(seed: int = 0, n_normal: int = 480, n_suspicious: int = 20):
    rng = random.Random(seed)
    rows = []
    for _ in range(n_normal):
        hour = rng.gauss(14, 3)                # daytime
        mb = abs(rng.gauss(5, 3))              # small transfers
        rows.append((round(hour, 2), round(mb, 2), 0))
    for _ in range(n_suspicious):
        hour = rng.gauss(2, 2)                 # small hours
        mb = abs(rng.gauss(40, 15))            # large transfers
        rows.append((round(hour, 2), round(mb, 2), 1))
    rng.shuffle(rows)
    return rows


def write(path: str = "logins.csv") -> None:
    rows = make()
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["hour", "megabytes", "label"])
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {path}")


if __name__ == "__main__":
    write()
