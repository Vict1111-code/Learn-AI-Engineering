# E05. Catch the canary

**Scenario.** To measure whether a model memorises rare strings, you plant a unique canary in the training data of a model you own, then scan its outputs for the canary afterwards (lesson 4). Here you build the scan.

**Task.** Write `find_canary(outputs, canary)`.

- `outputs` is a list of strings the model produced.
- `canary` is the unique string you planted.
- Return the list of indices `i` where `canary` appears **anywhere inside** `outputs[i]` (a substring match, not whole-string equality).

**Hints.** `[i for i, text in enumerate(outputs) if canary in text]`. The `in` operator tests substring containment.

**What if** you tested for exact equality instead of containment? The model rarely echoes a canary alone; it drops it inside a longer sentence. Equality would miss every real leak. Containment is what catches the memorised string.

**This is a piece of the project.** A clean canary scan is the memorisation half of your data-exposure finding.
