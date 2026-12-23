# E04. Build an autograd engine
**Scenario.** You will use PyTorch for the rest of this course. When it says "a leaf Variable that requires grad is being used in an in-place operation", or when your gradients are twice as large as they should be, you need to know what happens inside. So you build the inside, for single numbers, in about 100 lines.

**Task.** Write the class `Value`. It stores `data` (a float), `grad` (starts at `0.0`), the values it was made from, and how to pass the gradient back to them.

- Operations: `+`, `-`, `*`, `/`, unary `-`, and `**` with a plain number as the power. They must also work with plain numbers on **either** side, such as `2 * a`, `1 - a` and `3 / a`.
- Methods: `exp()`, `log()`, `tanh()`, `relu()`, `sigmoid()`. The slope of relu at 0 is 0, as in PyTorch.
- `backward()`: set this value's `grad` to 1 and fill in `grad` for everything it depends on, visiting each value only after all the values that use it. It must work on a chain of 2,000 operations, so do not use a recursive function.
- Gradients **add up**: if a value is used twice, both contributions count. Calling `backward()` on a second result adds to the gradients that are already there. Only leaves (values you created directly) keep adding: the intermediate values are cleared at the start of each `backward()`.

The tests compare your gradients with ten results computed by PyTorch 2.16.

**What if** you wrote `self.grad = ...` instead of `self.grad += ...`? Every test in which each value is used once would pass. Then `a * a` would give you half the right answer, and so would every real network.

**Hint.** To order the values without recursion, keep a list as your own stack of `(value, done)` pairs. When you first see a value, push it back as done and push its inputs. When you meet it again as done, add it to the order.
