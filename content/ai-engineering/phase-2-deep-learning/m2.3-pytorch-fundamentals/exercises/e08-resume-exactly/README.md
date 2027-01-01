# E08. Stop, save, continue, and change nothing
**Scenario.** A research group in Dakar trains on a shared university server that reboots every night for updates. Their rule: a run that was stopped and continued must end with **exactly** the same weights as a run that never stopped, to the last bit. Otherwise nobody can reproduce a result. Before writing the PyTorch version (exercise E04), you build the idea in NumPy, where every piece of state is in plain sight: the weights, the optimizer's velocity, the step counter and the random generator that picks the batches.

**Task.** The model is linear regression `X @ w`, trained with mini-batch SGD with momentum on `mean((X_b @ w - y_b)**2)`.

- `new_state(n_features, seed=0)`: a dict with `"w"` and `"velocity"` (zeros), `"step"` (0) and `"rng"`, the state of `np.random.default_rng(seed)` as given by `.bit_generator.state`.
- `train(state, X, y, steps, lr=0.05, momentum=0.9, batch_size=8)`: return a **new** state after `steps` steps; do not change the one you were given. At each step:
  1. rebuild the generator from the saved state (`rng = np.random.default_rng()`, then set `rng.bit_generator.state`), and take the batch `idx = rng.permutation(n)[:batch_size]`;
  2. `g = 2 * X_b.T @ (X_b @ w - y_b) / batch_size`, `velocity = momentum * velocity + g`, `w = w - lr * velocity`;
  3. add 1 to `step` and store the generator's new state.
- `to_json(state)`: a JSON **string** with everything in the state (arrays as lists of floats).
- `from_json(text)`: the state back, with `w` and `velocity` as float arrays.

**Why this is a piece of the project.** The project asks you to resume a run once and show that the curve did not jump. This exercise is the proof in miniature: if any one of the four pieces is missing from the checkpoint, the test that compares "never stopped" with "stopped and continued" fails.

**What if** you saved everything except the generator? After the restart the batches would come in a different order. The loss curve would look fine, and the final weights would differ in the fourth or fifth digit. The run is then not the run you described in your report, and a reviewer who repeats it gets other numbers.
