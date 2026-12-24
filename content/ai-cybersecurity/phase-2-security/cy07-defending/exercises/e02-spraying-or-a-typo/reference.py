from collections import defaultdict
from datetime import datetime


def seconds(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()


def find_spraying(events, window=1800, min_users=5):
    """Addresses that tried many names, and the names that then worked."""
    failed = defaultdict(list)
    for e in events:
        if not e["ok"]:
            failed[e["ip"]].append((seconds(e["time"]), e["user"]))
    found = []
    for ip, fails in sorted(failed.items()):
        fails.sort()
        start = 0
        for end in range(len(fails)):
            while fails[end][0] - fails[start][0] > window:
                start += 1
            if len({user for _, user in fails[start:end + 1]}) >= min_users:
                first = fails[0][0]
                won = sorted({e["user"] for e in events if e["ok"] and e["ip"] == ip and seconds(e["time"]) >= first})
                found.append({"ip": ip, "users": len({user for _, user in fails}), "succeeded": won})
                break
    return found
