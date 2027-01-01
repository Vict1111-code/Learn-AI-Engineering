---
id: c04
title: Retraining and promoting models safely
minutes: 45
---

## In plain words

A football coach does not change the team every week. The coach changes it when players are tired or when the other teams have changed how they play. Before a new player starts, the coach tests them in training with the same drills the old player did. If the new player is worse at the basics, they do not start, even if they scored in one match. The thing to remember: retrain for a clear reason, and let the new model in only if it is not worse where it matters.

## Concept

When the world moves, the fix is usually to retrain the model on recent data. **Continuous training** means the pipeline does this itself, on a trigger, and promotes the new model only if it passes a gate. Google Cloud's MLOps guide lists the common triggers: on demand, on a schedule, when new labelled data is available, when model performance degrades, and when data distributions change significantly.

A safe retraining loop has five parts:

1. **A trigger** with a written reason: accuracy below a floor on labelled data, drift in labelled data, a schedule, or a person's request.
2. **Training data selection**: which window of recent labelled data, whether to mix in older data, and never the golden test set.
3. **Evaluation** of the candidate and the current model on the same data: the fixed golden set and a holdout of recent labelled data the candidate did not train on.
4. **A gate**: promote only if the candidate is not worse on the golden set (beyond a small tolerance) and better or equal on recent data, overall and on the slices you care about.
5. **Promotion with a way back**: register the new version, release it like any change (a canary, Module 6.4), keep the previous version ready for rollback.

## Deep dive

**Why both datasets in the gate.** The golden set is fixed and hand-checked, so it catches a candidate that forgot how to handle older cases (forgetting) or learned from bad labels. Recent holdout data shows whether the candidate actually fits the current world. A candidate trained only on the last two weeks can score well on recent data and badly on the golden set; the gate refuses it.

**Keep the golden set honest.** It must never be used for training or tuning, by anyone. Refresh it deliberately, on a schedule, by adding hand-checked examples of new kinds of input (the app tickets, once they exist), and version it like code, so that scores are comparable within a version.

**The training window.** Recent data fits the current world; older data adds volume and coverage of rare cases. Common choices are a sliding window (the last N weeks), all data with recent weeks weighted more, or all data. Try them in tracked runs and let the gate decide.

**Cooldown and budgets.** Retraining has costs: compute, review, and the risk of each change. A cooldown (no more than one retrain every two weeks, say) stops the pipeline from retraining repeatedly on the same alarm before the new model has even been measured. Count retrains; a pipeline that retrains every week has thresholds that are wrong.

**Wait for labels.** An input drift alarm tells you the world changed, but you cannot train a better model until you have labels from the new world. Retraining on old data alone gives the old model again with a new version number. So drift alarms start a look and, if needed, a labelling effort; retraining starts when enough labelled examples exist.

**Feedback loops.** When the model's own predictions shape the labels (tickets the router sent to billing get labelled billing by tired agents, or a recommender only learns about the items it showed), retraining on them reinforces the model's mistakes. Break the loop with an independent sample: route a small share randomly or have a second person label a sample, and use those for evaluation.

**Automate the boring parts, keep a human on the surprising ones.** The pipeline can retrain and gate on its own; a person should look when the gate refuses a candidate, when retraining happens more often than expected, or when the trigger is a big drift alarm, because those are moments where something new is happening.

**The same loop for LLM features.** For prompts, retrieval indexes and fine-tuned models, "retraining" is a new prompt version, a re-indexed corpus or a new fine-tune. The parts stay the same: a trigger, an evaluation set (Module 5.1), a gate, a canary and a way back.

## Technical example

Run a gate on three candidates against the current model:

```python
def gate(candidate, current, tolerance=0.01):
    if candidate["golden"] < current["golden"] - tolerance:
        return False, "worse on the golden set"
    if candidate["recent"] < current["recent"]:
        return False, "worse on recent data"
    return True, "promote"

current = {"golden": 0.78, "recent": 0.64}
candidates = {
    "trained on last 3 weeks": {"golden": 0.86, "recent": 0.89},
    "trained on last week only": {"golden": 0.71, "recent": 0.91},
    "trained on bad labels": {"golden": 0.80, "recent": 0.60},
}
for name, scores in candidates.items():
    ok, reason = gate(scores, current)
    print(f"{name:28} -> {reason}")
```

It prints:

```text
trained on last 3 weeks      -> promote
trained on last week only    -> worse on the golden set
trained on bad labels        -> worse on recent data
```

The second candidate fits the new tickets best and would have been promoted by a gate that only looked at recent data. It has forgotten too much of the rest.

## Real-life scenario

A news app retrained its article recommender every night on the previous day's clicks. One week, a celebrity story dominated clicks, the nightly model learned to show celebrity stories to everyone, the next day's clicks were even more about celebrities, and within four days the front page was almost nothing else. Readers complained and engagement fell. The team added a gate on a fixed evaluation set of a month of balanced reading sessions, a cooldown, and a small share of randomly ordered articles to collect clicks the model did not cause.

**What if** the nightly retraining had been gated only on the previous day's clicks? Each new model would have looked better than the last on the very data that the previous model had shaped. The feedback loop would have passed every check.

## Common mistakes

- Retraining on an input drift alarm before there are labels from the new period.
- Using the golden set for training or tuning.
- Comparing the candidate on data it was trained on.
- No cooldown, so one alarm triggers several retrains.
- Promoting without a canary or a way back.
- Ignoring feedback loops in how labels are made.

## Check yourself

1. Name four triggers for retraining. Which need labelled data?
2. Why must the gate look at both the golden set and recent holdout data?
3. What is a feedback loop, and how can you break one?
4. The gate refused three candidates in a row. What would you look at?
