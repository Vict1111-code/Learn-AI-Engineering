"""Two hunts that one log line cannot answer: password spraying, and programs that call home at a steady rhythm.

    python3 hunt.py lab/            prints JSON
"""
import json
import re
import statistics
import sys
from collections import defaultdict
from datetime import datetime
from ipaddress import ip_address, ip_network
from pathlib import Path

LINE = re.compile(r"(?P<time>\S+) (?P<host>\S+) sshd\[\d+\]: (?P<what>Failed|Accepted) (?P<how>password|publickey) for "
                  r"(?P<invalid>invalid user )?(?P<user>\S+) from (?P<ip>\S+) port \d+")
WINDOW, MIN_USERS = 30 * 60, 5                  # five different names from one address in half an hour
MIN_CALLS, MAX_JITTER = 10, 0.1                 # ten calls, and the gaps differ by less than a tenth
OURS = ip_network("10.0.0.0/8")                 # the company's own network


def logins(path):
    for line in Path(path).read_text().splitlines():
        m = LINE.match(line)
        if m:
            yield {**m.groupdict(), "when": datetime.fromisoformat(m["time"].replace("Z", "+00:00")).timestamp(), "ok": m["what"] == "Accepted"}


def spraying(events):
    failed = defaultdict(list)
    for e in events:
        if not e["ok"]:
            failed[e["ip"]].append(e)
    found = []
    for ip, fails in failed.items():
        fails.sort(key=lambda e: e["when"])
        start = 0
        for end in range(len(fails)):                            # a window that slides over the failures
            while fails[end]["when"] - fails[start]["when"] > WINDOW:
                start += 1
            users = {e["user"] for e in fails[start:end + 1]}
            if len(users) >= MIN_USERS:
                first = fails[0]["when"]
                won = sorted({e["user"] for e in events if e["ok"] and e["ip"] == ip and e["when"] >= first})
                found.append({"ip": ip, "users": len({e["user"] for e in fails}), "succeeded": won})
                break
    return sorted(found, key=lambda x: x["ip"])


def beacons(records):
    calls = defaultdict(list)
    for r in records:
        if r.get("proto") == "tls" and ip_address(r["dst"]) not in OURS:    # our own backup is regular too, and inside
            calls[(r["src"], r["tls"]["sni"])].append(r["ts"])
    found = []
    for (src, sni), times in calls.items():
        times.sort()
        gaps = [b - a for a, b in zip(times, times[1:])]
        if len(times) >= MIN_CALLS and statistics.pstdev(gaps) / statistics.mean(gaps) <= MAX_JITTER:
            found.append({"src": src, "sni": sni, "every_seconds": round(statistics.median(gaps)), "calls": len(times)})
    return sorted(found, key=lambda x: (x["src"], x["sni"]))


def main(lab):
    lab = Path(lab)
    records = [json.loads(line) for line in (lab / "network.jsonl").read_text().splitlines() if line.strip()]
    return {"spraying": spraying(list(logins(lab / "auth.log"))), "beacons": beacons(records)}


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1] if len(sys.argv) > 1 else "lab"), indent=2))
