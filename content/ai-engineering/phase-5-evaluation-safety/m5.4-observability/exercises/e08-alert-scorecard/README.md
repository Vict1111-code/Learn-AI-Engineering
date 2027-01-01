# E08. Is the alert any good? A scorecard for one week

**Scenario.** Last week the on-call engineers at Kora Home wrote down three incidents, with the hour each started and ended. Your new alert on tool failures (E04) fired in seven hours of that week. Was it a good alert? You score it hour by hour against the incident log, like a classifier: how many of its alarms were real (precision), how many incident hours it caught (recall), how late it was for each incident, and how its accuracy compares with an alert that never fires at all.

Only the Python standard library is needed.

**Task.** In `solution.py`. Hours are integers. An incident is `(start, end)`, both hours included. `alerts` is a list of hours in which the alert fired.

- `incident_hours(incidents)`: the set of all hours covered by the incidents. Raise `ValueError` if an incident ends before it starts.
- `hour_confusion(hours, alerts, incidents)`: over the hours in `hours`, count `tp` (alert and incident), `fp` (alert, no incident), `fn` (incident, no alert) and `tn`.
- `scorecard(hours, alerts, incidents)`: `{"precision", "recall", "f1", "accuracy", "always_quiet_accuracy"}` rounded to 4 places, where the last is the accuracy of an alert that never fires (the share of hours with no incident). A rate with a zero denominator is `0.0`; compute F1 from unrounded values. Raise `ValueError` if `hours` is empty.
- `detection_delays(incidents, alerts)`: for each incident in order, the number of hours from its start to the first alert hour inside it, or `None` if the alert never fired during it.

**Why this is a piece of the project.** The project asks you to propose alerts that would have caught its three incidents sooner. This scorecard is how you show that your alert would have fired, how late, and how often it would have woken someone for nothing.

**What if** you only reported accuracy? Incidents are rare, so an alert that never fires scores about 93 percent. Accuracy says almost nothing here; recall and delay say whether the alert does its job, precision whether people will keep trusting it.

**What if** the alert catches every incident but fires 40 times a week? Recall is perfect and people mute it within a month. E04's baseline, traffic minimum and persistence rules exist to raise precision without losing the incidents.

*Adapted from the 01 Edu subject [Train and evaluate machine learning models, exercises 2 and 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/train-and-evalute-machine-learning-models), rewritten for this course.*
