# E07. The first broken number

**Scenario.** A weather start-up in Accra trains overnight and keeps a short record of every step: the gradient norm, the loss, and the outputs of each layer for one fixed batch. At 03:12 the loss became `nan`. Lesson 4 says the place where you *see* `nan` is rarely the place where it was *born*. You write three small tools that read such records: one finds the birthplace, one sees trouble coming, and one decides what the training loop should do with a suspicious step.

**Task.** NumPy and the standard library only.

- `first_bad(trace)`: `trace` is a list of `(name, array)` pairs, in the order in which the layers ran. Return `(name, kind)` for the **first** array that contains a value that is not finite, with `kind` `"nan"` if it contains any `nan`, otherwise `"inf"`. Return `None` if everything is finite.
- `spike(norms, factor=10.0, window=5)`: `norms` is the list of gradient norms, one per step. Return the first step `i` (from 1) whose norm is not finite, or is more than `factor` times the **median** of the up to `window` finite norms just before it. Return `None` if there is no such step. Steps before `i` with a non-finite norm do not count in the median.
- `guard(loss, grad_norm, max_norm)`: what a careful loop does with one step. `"skip"` if the loss or the norm is not finite (do not update, log it). `"clip"` if the norm is larger than `max_norm`. Otherwise `"ok"`.

**What if** you reported only the layer where the loss became `nan`? That is the last layer, every time, because `nan` spreads forward through every operation. The useful answer is the first layer where it appeared, and its kind: `inf` first usually means an overflow (an `exp` of a large number), `nan` first usually means `0 / 0`, `log` of a negative number, or `inf - inf`.

**What if** the norm grows from 2 to 30 to 400 before the `nan`? Then `spike` fires two steps early, at 30, and you know it is an explosion, not a division by zero. Lower the learning rate or clip. A `nan` with no spike before it points to a single bad operation or a bad batch instead.

**Why this is a piece of the project.** These three functions are the part of `doctor.py` that reads logs, and `guard` is a line for the training template. Sick run 4 ("`nan` at once") and 5 ("explodes") of your playbook are told apart by `spike`.
