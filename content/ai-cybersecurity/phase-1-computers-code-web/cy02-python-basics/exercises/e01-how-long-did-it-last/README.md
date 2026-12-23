# E01. How long did it last?

**Scenario.** Your report says that an attack lasted `4215` seconds. Mrs. Bello looks at you and says nothing. People think in hours and minutes.

**Task.** Write `duration(seconds)`. It **returns** text:

| seconds | returns |
| --- | --- |
| `45` | `"45 s"` |
| `138` | `"2 min 18 s"` |
| `120` | `"2 min 0 s"` |
| `4215` | `"1 h 10 min 15 s"` |

- Below one minute, show only seconds.
- Below one hour, show minutes and seconds.
- Otherwise show hours, minutes and seconds.

**Hints.** `//` tells you how many whole times it fits, and `%` tells you what is left over. Work out the hours first, then the minutes from what is left.

You need a small `if` here. Lesson 2 explains it fully, but this is enough: `if hours > 0:`, then an indented `return`.

**What if** you used `print` and not `return`? You would see the right answer on the screen, and every test would still fail. The report cannot use something that was only shown.

**This is a piece of the project.** Your report says how long each attack lasted.
