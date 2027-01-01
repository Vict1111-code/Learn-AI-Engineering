def missing(papers):
    return sorted({b for p in papers.values() for b in p["builds_on"] if b not in papers})


def reading_order(papers):
    if missing(papers):
        raise ValueError(f"unknown papers: {missing(papers)}")
    done, order = set(), []
    while len(order) < len(papers):
        ready = [n for n, p in papers.items() if n not in done and all(b in done for b in p["builds_on"])]
        if not ready:
            raise ValueError("the papers build on each other in a circle")
        nxt = min(ready, key=lambda n: (papers[n]["year"], n))
        order.append(nxt)
        done.add(nxt)
    return order


def depth(papers, name):
    below = papers[name]["builds_on"]
    return 1 + max(depth(papers, b) for b in below) if below else 0


def leads_to(papers, name):
    found, frontier = set(), [name]
    while frontier:
        current = frontier.pop()
        for n, p in papers.items():
            if current in p["builds_on"] and n not in found:
                found.add(n)
                frontier.append(n)
    return sorted(found)
