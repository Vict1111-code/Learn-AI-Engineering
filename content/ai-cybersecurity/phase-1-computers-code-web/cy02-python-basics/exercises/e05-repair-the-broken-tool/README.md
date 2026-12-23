# E05. Repair the broken tool

**Scenario.** Somebody at the clinic wrote a small program before you came, and left. It should answer: *how many failed logins were there on each day, and which day was the worst?* It does not work, and nobody can ask the author.

You will spend more of your career repairing other people's code than writing new code. This is practice for that.

**Task.** The starter has **five** mistakes. Some stop the program. Some only give a wrong answer. Find and repair all of them. Do not start again from zero: change as little as you can.

- `failed_by_day(lines)` returns a dictionary such as `{"Jan 12": 1, "Jan 13": 57}`. The day is the first two words of a line. Only lines with `Failed password` count. Empty lines are ignored.
- `worst_day(by_day)` returns the day with the most failures, or `None` if there are none.

**How to work.**

1. Press *Run tests* and read the **last** line of the first message. Which line, and why?
2. Repair one thing. Run again.
3. When there are no more error messages but a test still fails, print the values in the middle.
4. For each mistake, write a short comment in the code: what it was, and how you found it.

**What if** you put `try:` and `except:` around everything until the messages stop? Try it. The tests will show you why it does not help: the messages go away and the answers are still wrong.

**This is a piece of the project.** The project asks you to survive bad input. You cannot do that until you can read what Python tells you.
