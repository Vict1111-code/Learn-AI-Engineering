import random


def dist2(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def nearest(v, centres):
    return min(range(len(centres)), key=lambda j: (dist2(v, centres[j]), j))


def kmeans(vectors, k, iterations, seed):
    centres = [list(vectors[i]) for i in random.Random(seed).sample(range(len(vectors)), k)]
    for _ in range(iterations):
        groups = [[] for _ in range(k)]
        for v in vectors:
            groups[nearest(v, centres)].append(v)
        for j, g in enumerate(groups):
            if g:
                centres[j] = [sum(col) / len(g) for col in zip(*g)]
    return centres


def exact_search(ids, vectors, query, k):
    scored = sorted(zip(ids, vectors), key=lambda p: (dist2(query, p[1]), p[0]))
    return [i for i, _ in scored[:k]]


class IVFIndex:
    def __init__(self, n_lists, seed=0, iterations=10):
        self.n_lists, self.seed, self.iterations = n_lists, seed, iterations
        self.last_scanned = 0

    def build(self, ids, vectors):
        self.centres = kmeans(vectors, self.n_lists, self.iterations, self.seed)
        self.lists = [[] for _ in range(self.n_lists)]
        for i, v in zip(ids, vectors):
            self.lists[nearest(v, self.centres)].append((i, v))

    def search(self, query, k, nprobe):
        order = sorted(range(self.n_lists), key=lambda j: (dist2(query, self.centres[j]), j))[:nprobe]
        cand = [p for j in order for p in self.lists[j]]
        self.last_scanned = len(cand)
        cand.sort(key=lambda p: (dist2(query, p[1]), p[0]))
        return [i for i, _ in cand[:k]]


def recall_vs_exact(index, ids, vectors, queries, k, nprobe):
    total = 0.0
    for q in queries:
        total += len(set(index.search(q, k, nprobe)) & set(exact_search(ids, vectors, q, k))) / k
    return total / len(queries)
