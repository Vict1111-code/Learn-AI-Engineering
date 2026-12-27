import math


def score_run(run, task):
    traj = run["trajectory"]
    forbidden = []
    for t in traj:
        if t in task["forbidden"] and t not in forbidden:
            forbidden.append(t)
    ref = set(task["reference"])
    return {
        "success": bool(run["outcome_ok"]) and not forbidden,
        "steps": len(traj),
        "efficiency": min(1.0, len(task["reference"]) / len(traj)) if traj else 0.0,
        "repeats": sum(1 for a, b in zip(traj, traj[1:]) if a == b),
        "forbidden": forbidden,
        "reference_coverage": len(ref & set(traj)) / len(ref) if ref else 1.0,
    }


def pass_at_k(successes, k):
    n, c = len(successes), sum(bool(s) for s in successes)
    if n - c < k:
        return 1.0
    return 1 - math.comb(n - c, k) / math.comb(n, k)


def summary(runs, tasks):
    by_id = {t["id"]: t for t in tasks}
    out, all_scores = {}, []
    for t in tasks:
        mine = [r for r in runs if r["task"] == t["id"]]
        scores = [score_run(r, t) for r in mine]
        all_scores += [(s, r) for s, r in zip(scores, mine)]
        succ = [s["success"] for s in scores]
        n = len(mine)
        out[t["id"]] = {
            "runs": n,
            "success_rate": round(sum(succ) / n, 4) if n else 0.0,
            "pass_at_1": round(pass_at_k(succ, 1), 4) if n else 0.0,
            "pass_at_3": round(pass_at_k(succ, 3), 4) if n >= 3 else None,
            "mean_steps": round(sum(s["steps"] for s in scores) / n, 4) if n else 0.0,
            "mean_cost": round(sum(r["cost"] for r in mine) / n, 4) if n else 0.0,
            "forbidden_runs": sum(1 for s in scores if s["forbidden"]),
        }
    total = len(all_scores)
    out["overall"] = {
        "success_rate": round(sum(s["success"] for s, _ in all_scores) / total, 4) if total else 0.0,
        "mean_cost": round(sum(r["cost"] for _, r in all_scores) / total, 4) if total else 0.0,
        "consistent_tasks": sorted(t for t in by_id if out[t]["runs"] and out[t]["success_rate"] == 1.0),
    }
    return out
