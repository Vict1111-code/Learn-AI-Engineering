# E03. What is eating the memory?

**Scenario.** The clinic's computer is very slow. The manager wants to buy a new one. Before she spends the money, you saved a list of the running programs in `processes.txt`:

```text
USER PID CPU MEM COMMAND
root 1 0.0 0.3 /sbin/init
```

The columns are separated by one space. `MEM` is the percentage of memory that each program uses.

**Task.** Print two things, in this order:

1. The **three programs that use the most memory**, biggest first. Print only two columns: `MEM` and `COMMAND`. Do not print the header line.
2. Every program that was started from `/tmp`. Print the whole line. Programs do not normally live in `/tmp`, so each one deserves a question.

**Hints.**
- `tail -n +2` starts at line 2, which skips the header.
- `sort -k4 -rn` sorts by the fourth column, as numbers, biggest first.
- `cut -d' ' -f4,5` keeps columns 4 and 5.

**What if** the list shows plenty of free memory and one program from `/tmp` using 95% of the processor? A new computer would not help. You would be moving the problem to a faster machine.

**This is a piece of the project.** Your report must say what is wrong *and* what is not worth paying for.
