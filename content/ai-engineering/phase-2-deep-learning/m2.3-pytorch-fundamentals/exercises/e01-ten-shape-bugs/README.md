# E01. Ten shape bugs
**Scenario.** You take over a repository on a Friday afternoon. Ten small functions are wrong. Some crash, and those are the friendly ones. Others return a number, and the model has been training on nonsense for weeks.

**Task.** Repair each function in `solution.py`. The docstring is right and the code is wrong. Every bug can be fixed in one or two lines. `B` is the batch size, `C` channels, `H` and `W` height and width, `T` time steps, `D` features, `V` vocabulary size.

Before you change anything, write the shape of every tensor next to each line as a comment. Then find the line where the shapes stop making sense.

**Which are silent?** After you finish, make a list of the bugs that did *not* raise an error with the shapes used in real life. Numbers 2, 4, 8, 9 and 10 can all pass without a word.

**What if** the batch size happened to equal the number of features while you were testing? Several of the loud bugs would become silent too. This is why good tests use sizes that are all different, such as 2, 3, 5 and 7.
