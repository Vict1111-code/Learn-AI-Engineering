# E02. Read the login log

**Scenario.** Mrs. Bello says staff "sometimes cannot log in". You have `auth.log` from the clinic's computer. You want to know whether that is people forgetting passwords or someone guessing them.

**Task.** Print two things, in this order:

1. The **number** of failed password attempts, on a line by itself.
2. The **addresses** that failed, each with its count, the biggest first. Use the form that `uniq -c` prints.

For example:

```text
4
      3 203.0.113.9
      1 192.168.1.20
```

**Hints.**
- Failed attempts contain the words `Failed password`.
- An address is four groups of digits with dots between. `grep -oE` prints only the part that matches.
- Build the pipe one step at a time in the terminal.

Your script is tested on **two different days' logs**, so do not type the numbers yourself.

**What if** you counted every line that contains an address? Successful logins would be counted as attacks, and you would accuse a nurse of hacking.

**This is a piece of the project.** Your check script prints exactly this section.
