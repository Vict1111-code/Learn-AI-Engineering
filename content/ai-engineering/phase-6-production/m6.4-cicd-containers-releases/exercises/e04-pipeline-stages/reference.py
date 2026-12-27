def stages(pipeline):
    for job, needs in pipeline.items():
        for n in needs:
            if n not in pipeline:
                raise ValueError(f"{job} needs unknown job {n}")
    done, result = set(), []
    while len(done) < len(pipeline):
        ready = sorted(j for j, needs in pipeline.items() if j not in done and all(n in done for n in needs))
        if not ready:
            raise ValueError("the needs form a cycle")
        result.append(ready)
        done.update(ready)
    return result


def downstream(pipeline, job):
    found, frontier = set(), {job}
    while frontier:
        nxt = {j for j, needs in pipeline.items() if any(n in frontier for n in needs)} - found
        found |= nxt
        frontier = nxt
    return sorted(found)


def run(pipeline, outcomes):
    result = {}
    for stage in stages(pipeline):
        for job in stage:
            if all(result[n] == "success" for n in pipeline[job]):
                result[job] = outcomes.get(job, "success")
            else:
                result[job] = "skipped"
    return result


def critical_path(pipeline, minutes):
    finish = {}
    for stage in stages(pipeline):
        for job in stage:
            finish[job] = max((finish[n] for n in pipeline[job]), default=0.0) + minutes[job]
    return round(max(finish.values(), default=0.0), 1)
