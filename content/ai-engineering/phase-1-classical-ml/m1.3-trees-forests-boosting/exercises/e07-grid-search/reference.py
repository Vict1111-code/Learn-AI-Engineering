import itertools


def param_grid(grid):
    names = sorted(grid)
    return [dict(zip(names, values)) for values in itertools.product(*(grid[n] for n in names))]


def grid_search(score_fn, grid, higher_is_better=True):
    results = [(p, score_fn(p)) for p in param_grid(grid)]
    best_params, best_score = results[0]
    for p, s in results[1:]:
        if (s > best_score) if higher_is_better else (s < best_score):
            best_params, best_score = p, s
    return best_params, best_score, results


def simplest_within(results, tol, complexity, higher_is_better=True):
    scores = [s for _, s in results]
    if higher_is_better:
        best = max(scores)
        ok = [p for p, s in results if s >= best - tol]
    else:
        best = min(scores)
        ok = [p for p, s in results if s <= best + tol]
    choice = ok[0]
    for p in ok[1:]:
        if complexity(p) < complexity(choice):
            choice = p
    return choice
