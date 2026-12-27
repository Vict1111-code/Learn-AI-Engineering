# E04. The confidence gap

**Scenario.** Membership inference rides on the model being more confident on data it trained on (lesson 4). You measure the exposure: the confidence gap, and how well a simple threshold attacker separates members from non-members.

**Task.** Using NumPy, write `membership_signal(members, non_members)`, two arrays of model confidence values.

- `gap` = `members.mean() - non_members.mean()`.
- A threshold attacker guesses "member" when a confidence is **above** the midpoint of the two means. Compute its accuracy over all members (truth 1) and non-members (truth 0).
- Return `{"gap": gap, "accuracy": accuracy}` as floats.

**Hints.** `threshold = (members.mean() + non_members.mean()) / 2`. Concatenate the two arrays, build the truth array (`[1]*len(members) + [0]*len(non_members)`), compare `conf > threshold`, and take the mean of correct guesses.

**What if** you fixed the threshold at `0.5` instead of the midpoint? On a model whose confidences all sit above `0.5`, the attacker would call everyone a member and look either perfect or useless for the wrong reason. The midpoint adapts to the model.

**This is a piece of the project.** The gap and the attacker accuracy are your data-leak finding.
