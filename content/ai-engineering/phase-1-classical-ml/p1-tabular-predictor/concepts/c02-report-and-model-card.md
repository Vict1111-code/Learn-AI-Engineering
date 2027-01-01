---
id: c02
title: "The report and the model card: being believed"
minutes: 30
---

## In plain words

When a mechanic finishes a job, the owner wants one sentence: is the car safe, what did it cost, and what should I watch? The next mechanic wants the service book: what was changed, and what must not be done. Your report is the first, for the manager. Your model card is the second, for whoever runs or checks the model later. Both fit on one page. Remember: if a busy reader cannot act on your page in two minutes, the work is not finished.

## Concept

Your code will be read by a few engineers. Your report decides whether anything happens. A **report** answers a manager's question: what should we do, what will it bring, and what could go wrong? A **model card** answers a different reader, the person who has to run or check the model later: what is it for, how was it tested, and where must it not be used? Both are one page. Both are also what a recruiter opens first in your repository.

## Deep dive

**The report puts the answer first.** People stop reading early, so write in this order:

1. **Recommendation**, in two sentences, with the number that matters.
2. **How sure you are:** the comparison with the simple rule, with an interval.
3. **How it works**, in words a field agent understands: the three or four things that raise the risk.
4. **Where it fails:** the group it serves worst, and what to do about them.
5. **What you found in the data** and what should be fixed at the source.
6. **What happens next:** how to try it safely, what to measure, and when to stop.

**Write numbers people can use.** "Precision at 150 is 0.61" becomes "about 91 of the 150 customers we visit would really have missed their payment; with the current rule it is about 86". Give an interval in words too: "the improvement is real, but may be as small as half of this".

**One chart at most, and only if it changes the decision.** Label it with the conclusion ("Risk doubles before the harvest"), not with the variables.

**The model card is a contract.** It has: purpose and *out-of-scope* uses, training data and dates, features and those left out on purpose, scores with intervals and by group, limits, how to retrain, and who to ask. The out-of-scope part protects people. A model built to choose friendly visits must not quietly become a reason to disconnect someone's power.

**Say what you did not do.** "I did not check whether visits work equally well in every region" is not a weakness in a report. It is the reason to trust the rest.

**Fairness belongs in both.** If the model visits farmers much more often than others, say so, and explain why that is or is not acceptable for this use.

**Let the reader check you.** A short README says how to install, run and test, and how long it takes. Try it yourself in a new, empty folder. That single test finds most of the reasons a project does not run on someone else's machine.

**Do not let a language model write your conclusions.** It can fix your grammar. It has not seen your data, and it will happily claim things you did not measure. In an interview you will be asked about every sentence.

## Real-life scenario

A solar company uses a well-documented model to choose friendly visits. Six months later a new manager finds it and wants to use the score to cut off high-risk customers automatically. What if there were no model card? The model would be used for a purpose nobody tested, where a wrong answer leaves a family in the dark. The card says: *"Not for disconnection or credit decisions. About 4 in 10 customers on the list would have paid."* The idea stops in the meeting.

## Common mistakes

- Beginning the report with the dataset and the libraries.
- Metrics with no comparison and no uncertainty.
- A model card copied from a template, with empty sections.
- Hiding the group where the model fails.
- A README that only works on your own machine.

## Check yourself

1. Rewrite "logistic regression achieved an AP of 0.60" for a field manager.
2. Which use of this model would you forbid in the card, and why?
3. What if your model is no better than the simple rule? What does your report recommend, and is the project a failure?
4. Name one thing you did not test, and how you would test it with real visits.
