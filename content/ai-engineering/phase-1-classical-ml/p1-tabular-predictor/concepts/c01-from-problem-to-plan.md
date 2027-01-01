---
id: c01
title: "From problem to plan: eight hours, well spent"
minutes: 30
---

## In plain words

Before cooking for a wedding, a caterer asks how many guests are coming, what the budget is and whether anyone has an allergy. Only then is the menu chosen. A project works the same way: turn the question into a number you can measure, build the simplest thing that answers it, and compare it with a plain rule. Stop when the answer is good enough for the decision. Remember: most of the time goes into the question, the data and the checks, not into the fanciest model.

## Concept

In the modules, each task told you which tool to use. Here nobody does. The skill you are practising is **choosing**: turning a business question into something you can measure, building the simplest thing that answers it, and stopping when the answer is good enough. Most portfolio projects fail by spending seven hours on the model and one on everything else. This guide gives you an order of work that avoids that.

## Deep dive

**Write the decision first.** Before you open the data, finish this sentence: *"Every month, someone will look at the model's output and do ___."* Here a team of field agents can visit 150 customers a month. So the question is not "who will miss a payment?" but "which 150 visits are worth the most?". That sentence chooses your metric, your baseline and your report.

**Turn costs into a number.** A visit costs ₦2,000. When it reaches a customer who really was going to miss, it works 35% of the time and saves about ₦18,000. The expected gain of visiting a customer with risk `p` is `p * 0.35 * 18000 - 2000`. You will see below that this gives you a break-even risk for free.

**A plan for eight hours.**

| Hours | Work | Done when |
|---|---|---|
| 1 | Read the data, list its problems, write the framing | Every column has a line in your notes: meaning, problems, *when it is known* |
| 1 | Cleaning with tests, time split, rule baseline | The checker accepts predictions from the simple rule, and only the score check fails |
| 2 | Features and a pipeline with logistic regression | You beat the rule on the validation months |
| 1.5 | Two more models, a few settings each, all logged | You can say which is best and whether the difference is real |
| 1 | Error analysis by region, agent and month | You can name one group the model serves badly |
| 1.5 | Report, model card, README, final test run | A stranger can run it and a manager can decide from it |

**Get to the end early, then improve.** After two hours you should have something complete and poor: a rule, a split, valid predictions, a report with empty headings. Every later step improves something that already works. If you run out of time, you still have a project.

**Look for problems before you model.** This export has several planted ones, of the kinds you met in Modules 1.1, 1.6 and 1.7. Compare numbers across regions and months. Look for customers who appear twice in a month. Ask of each column whether you could know it *on the last day of the month*, before the next payment is due.

**Use the test months once.** Choose everything on September and October. The checker shows you the test score every time you run it, which is a temptation. Treat it as a gate that says yes or no, not as a dial to turn.

**Know when to stop.** If two models differ by less than their uncertainty, take the simpler one and move on. The last hour is worth more in the report than in the model.

## Technical example

```python
visit_cost, saved, works = 2000, 18000, 0.35

break_even = visit_cost / (saved * works)
print("a visit pays for itself above a risk of", round(break_even, 3))

def month_value(hits, visits=150):
    return hits * works * saved - visits * visit_cost

for precision in (0.25, 0.32, 0.57, 0.61):
    print(f"precision {precision:.2f} among 150 visits: {month_value(precision * 150):>9,.0f} naira a month")
```

Running it prints:

```text
a visit pays for itself above a risk of 0.317
precision 0.25 among 150 visits:   -63,750 naira a month
precision 0.32 among 150 visits:     2,400 naira a month
precision 0.57 among 150 visits:   238,650 naira a month
precision 0.61 among 150 visits:   276,450 naira a month
```

Four points of precision, from 0.57 to 0.61, are worth about ₦38,000 a month here. That is the sentence a manager wants: not "average precision improved by 0.06", but what the improvement buys and what it costs to run.

## Real-life scenario

Two engineers get this brief. The first trains twelve models and reaches the best score in the company, then presents a table of metrics. The manager asks, "So whom do we visit on Monday?" and there is no answer. The second delivers a slightly weaker model with a list of 150 customers, the expected value of the list, and a warning that it works poorly for new customers. What if you were the manager? You would use the second one on Monday, and you would call that engineer again.

## Common mistakes

- Starting with the model instead of the decision.
- No baseline, so nobody can tell whether the model earns its keep.
- Tuning until the money and time are gone, then writing the report in ten minutes.
- Watching the test score while making choices.
- Hiding weaknesses that the reader will discover next month.

## Check yourself

1. The team can suddenly afford 400 visits a month. What changes in your metric, and should they use all 400?
2. Why is "average precision" more useful here than accuracy, when about 6% of payments are missed?
3. What if a visit costs ₦7,000? Is there any customer worth visiting?
4. Which column would you be most suspicious of, and what question would settle it?
