# E08. From a budget to a plan
**Scenario.** A university lab in Ibadan has won a grant: 2,000 GPU-hours on a cloud of H100s. The board asks three questions. How large a model can we train well with that? On how many tokens? How many days, and what will it cost? You write the plan sheet that answers all of them from one budget, with the rules of lessons 2 and 3.

Only the Python standard library is needed. `peak` is in FLOPs per second for one GPU, `utilization` is the share of it that you really reach.

**Task.**

- `budget_flops(gpu_hours, peak, utilization)`: the training work that the budget buys. Raise `ValueError` unless `0 < utilization <= 1`.
- `chinchilla_plan(flops, tokens_per_param=20)`: with `flops = 6 · n · tokens` and `tokens = tokens_per_param · n`, return `(n, tokens)` as floats.
- `gpu_hours_for(n, tokens, peak, utilization)`: the GPU-hours that `6 · n · tokens` takes.
- `days(gpu_hours, gpus)`: the calendar days on `gpus` GPUs working together.
- `cost(gpu_hours, price_per_gpu_hour)`: the bill.
- `tokens_per_param(n, tokens)`: the ratio. About 20 is "Chinchilla-optimal". Much more means a smaller model trained longer, which costs more now but is cheaper to run later.
- `plan_sheet(gpu_hours, gpus, peak, utilization, price_per_gpu_hour, tokens_per_param=20)`: a dict with the keys `"flops"`, `"params"`, `"tokens"`, `"days"` and `"cost"`, from the functions above.

**Why this is a piece of the project.** The project is a training plan for a billion parameters. `plan_sheet` is its first table, and the project asks you to explain every number in it. E01 gave you the model side, this gives you the budget side.

**What if** the utilization is 20% instead of 40%? The same money buys half the work, and the best model shrinks to about 70% of its size (the square root of a half). Of all the numbers on the sheet, utilization is the one to measure first, on a short run, before you sign anything.
