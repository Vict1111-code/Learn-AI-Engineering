# E07. What did the training cost?

**Scenario.** A lab's technical report (invented for this exercise) says: "We trained our 7B model on 2 trillion tokens using 512 GPUs for 21 days." A funder in Kigali asks you two questions: is that believable, and what would it cost to do the same? Papers rarely give the bill, but they give enough to work it out: the 6·N·D rule from E02, the peak speed of the chips from their data sheet, and the share of that peak that good training code reaches, the **model FLOPs utilization** (MFU). You write the calculator.

Only the Python standard library is needed. `peak` is the peak FLOPs per second of one GPU for the number format used in training.

**Task.**

- `gpu_hours(flops, peak, mfu)`: the GPU-hours that `flops` need at a share `mfu` of the peak. Raise `ValueError` unless `0 < mfu <= 1`.
- `days(flops, gpus, peak, mfu)`: the wall-clock days on `gpus` GPUs working together.
- `implied_mfu(params, tokens, gpus, days_used, peak)`: the MFU the claim implies: the training FLOPs `6 · params · tokens`, divided by what the GPUs could have done at their peak in that time.
- `plausible(params, tokens, gpus, days_used, peak, low=0.2, high=0.7)`: `True` if the implied MFU is between `low` and `high`, inclusive. Below 20 %, the claim is possible but wasteful (or the numbers leave something out). Above 70 %, it is very unlikely for a model this size: look for a mistake, or for FLOPs that were not counted, such as a shorter training than the text suggests.
- `cost(flops, peak, mfu, price_per_gpu_hour)`: the rental cost of the GPU-hours.

**Why this is a piece of the project.** A compute estimate is one of the numbers you can check in a summary: GPT-3's 3.14·10²³ FLOPs in E02, and here what such a run means in GPU-days and money.

**What if** the report does not say which number format it used? An A100 has a peak of 312 TFLOPS in bf16 but 19.5 in plain fp32. The implied MFU changes sixteen times. Say which peak you assumed, and why: large models are trained in bf16 or fp16 almost always.
