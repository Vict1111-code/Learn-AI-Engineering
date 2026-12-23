# E03. Is this password any good?

**Scenario.** After the attack, Mrs. Bello wants new passwords for everybody. The old rule on the wall says "a capital letter, a number and a symbol". So everyone chose `Password1!`. You are going to replace the rule with one that works.

**Task.** Write `password_problem(password, username, common)`. It returns a text with the **first** problem that it finds, in this order, or `None` if the password is fine:

1. shorter than 15 characters: `"too short"`
2. contains the username, with capital or small letters: `"contains the username"`
3. contains any of the words in the list `common`, with capital or small letters: `"contains a common password"`

Do **not** ask for capitals, numbers or symbols. The current advice from NIST is length, and a list of passwords that are known to be bad.

**Hints.** Compare small letters with small letters: `password.lower()`. `x in y` tells you whether text x is somewhere inside text y. Return early.

**What if** the username is empty? `"" in "anything"` is `True` in Python, so *every* password would be refused. Decide what should happen. The tests check it.

**What if** your function printed the password, "to help with debugging"? It would now be on a screen and in a log. Return the *problem*, never the password.

**This is a piece of the project.** "Change the passwords" will be in your report. Now you can say what a good one is, and check it.
