from math import comb


def _check(n, c, k):
    if k > n or c > n:
        raise ValueError(f"need k <= n and c <= n, got n={n}, c={c}, k={k}")


def pass_at_k(n, c, k):
    _check(n, c, k)
    return 1 - comb(n - c, k) / comb(n, k)


def pass_hat_k(n, c, k):
    _check(n, c, k)
    return comb(c, k) / comb(n, k)


def summarize(results, k):
    runs = [r for rs in results.values() for r in rs]
    at = [pass_at_k(len(rs), sum(rs), k) for rs in results.values()]
    hat = [pass_hat_k(len(rs), sum(rs), k) for rs in results.values()]
    return {
        "success_rate": round(sum(runs) / len(runs), 3),
        "pass_at_k": round(sum(at) / len(at), 3),
        "pass_hat_k": round(sum(hat) / len(hat), 3),
    }


def flaky(results):
    return sorted(t for t, rs in results.items() if any(rs) and not all(rs))
