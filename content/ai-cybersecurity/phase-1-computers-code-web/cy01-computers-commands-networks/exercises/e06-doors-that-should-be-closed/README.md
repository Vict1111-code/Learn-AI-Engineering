# E06. Doors that should be closed

**Scenario.** You saved the list of open ports on the clinic's computer in `ports.txt`. The IT supplier gave you `expected.txt`, a list of the ports that *should* be open to the network, one number per line.

A port that is open to the network and not on the list is a question that needs an answer today.

**Task.** Print the port numbers that are **listening on every network** (`0.0.0.0`) and are **not** in `expected.txt`. One per line, smallest first.

**The steps.**
1. Keep the lines with `LISTEN`.
2. `tr -s ' '` squeezes repeated spaces into one, so that `cut` can find the columns.
3. Column 4 is the local address, such as `0.0.0.0:22`.
4. Keep the ones that start with `0.0.0.0`.
5. Take the part after the colon.
6. Remove the expected ones: `grep -vxFf expected.txt`. It reads: *remove (`-v`) whole lines (`-x`) that are listed, as plain text (`-F`), in this file (`-f`)*.
7. Sort as numbers.

**What if** you left out `-x`? With `22` in the expected list, port `2222` would be removed as well, because it *contains* 22. Attackers like ports such as 2222. Try it both ways in the terminal.

**What if** a database is on `127.0.0.1:5432`? Only programs on the same computer can reach it. It must not appear in your answer.

**This is a piece of the project.** Unexpected open doors are the third section of your report.
