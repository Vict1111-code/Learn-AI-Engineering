import statistics
from collections import defaultdict
from ipaddress import ip_address, ip_network


def find_beacons(records, min_calls=10, max_jitter=0.1, ours="10.0.0.0/8"):
    """Pairs of computer and name that call at a steady rhythm."""
    inside = ip_network(ours)
    calls = defaultdict(list)
    for r in records:
        if r.get("proto") == "tls" and ip_address(r["dst"]) not in inside:
            calls[(r["src"], r["tls"]["sni"])].append(r["ts"])
    found = []
    for (src, sni), times in sorted(calls.items()):
        if len(times) < min_calls:
            continue
        times.sort()
        gaps = [b - a for a, b in zip(times, times[1:])]
        mean = statistics.mean(gaps)
        if mean > 0 and statistics.pstdev(gaps) / mean <= max_jitter:
            found.append({"src": src, "sni": sni, "every_seconds": round(statistics.median(gaps)), "calls": len(times)})
    return found
