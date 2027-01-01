# E07. Which component failed first?

**Scenario.** An end-to-end eval of Kora Home's assistant shows 6 failures in 8 cases. For each case you also ran the component checks: did the **router** pick the right route, did the **retriever** bring the right passage, did the **generator** answer faithfully from what it got, did the final **checker** let only safe answers out? You blame each failure on the first stage that went wrong, because a generator that answers from the wrong passage is a retrieval problem first.

Only the Python standard library is needed.

**Task.** In `solution.py`. A record is `{"id": str, "checks": {stage: bool}}`. The default stages, in pipeline order, are `("route", "retrieve", "generate", "check")`.

- `first_failure(record, stages=STAGES)`: the first stage, in the order of `stages`, whose check is `False`; `None` if all passed. Raise `ValueError` if a stage in `stages` has no result in the record.
- `attribute(records, stages=STAGES)`: a dict with every stage (in order) and `"passed"`, counting how many records each stage was the first to fail, and how many passed everything.
- `blame_share(records, stages=STAGES)`: each stage's share of the **failed** records, rounded to 4 places; all `0.0` if nothing failed.
- `masked(records, stages=STAGES)`: for every record where more than one stage failed, `(id, first_failing_stage, [later failing stages in order])`, in record order.

**Why this is a piece of the project.** The project diagnoses each planted bug from its failing checks. Attributing failures to the first broken component is the first step of that diagnosis.

**What if** the generator's own eval score is low, but most of its failures are masked by retrieval? Fixing the generator prompt first would change little. Fix retrieval, run again, and the generator's real failure rate shows itself.

**What if** the checker fails on a case where everything before it was right? Then the checker blocked a good answer, or let a bad one through. Look at which: both are real failures, but only one reaches the customer.
