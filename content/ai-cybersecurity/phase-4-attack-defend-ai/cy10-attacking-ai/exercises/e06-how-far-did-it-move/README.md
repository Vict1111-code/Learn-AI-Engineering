# E06. How far did it move

**Scenario.** A poisoning assessment measures the bend: how far a class centre moves as poisoned points are added (lesson 5). An averaging model's centre is dragged by what you add, so a small poisoned fraction can move it a lot.

**Task.** Using NumPy, write `poisoned_centre(clean, poison_point, n_poison)`.

- `clean` is an array of shape `(n, d)`: the honest points.
- `poison_point` is a length-`d` array: the attacker's planted point.
- `n_poison` is how many copies of `poison_point` the attacker adds.
- Return the mean (over axis 0) of the clean points **plus** `n_poison` copies of `poison_point`, as a length-`d` array.

**Hints.** Stack `n_poison` copies with `np.tile(poison_point, (n_poison, 1))` (handle `n_poison == 0`), `np.vstack` onto `clean`, then `.mean(axis=0)`. Or compute the weighted mean directly: `(clean.sum(0) + n_poison * poison_point) / (len(clean) + n_poison)`.

**What if** you ignored `n_poison` and added a single copy? You would report almost no movement and call the model robust, when a cluster of planted points is exactly what bends it. The count is the attack's strength.

**This is a piece of the project.** The centre's movement per poisoned point is your poisoning finding.
