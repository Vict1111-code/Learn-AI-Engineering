---
id: c05
title: Running it in production
minutes: 45
---

## In plain words

Think of a shop that runs on its own generator. You test it with the real load before the busy season, not with one bulb. You start the second generator before the queue forms, because it takes minutes to warm up. You watch the fuel gauge, not only whether the lights are on, and you keep a way to buy power elsewhere if both fail. The one thing to remember: test with real traffic, scale up early, and treat every change as a careful release.

## Concept

A plan on paper (lessons 1 to 4, and the project) gives you a starting point. Before you commit to hardware, and while you run it, you need evidence and the usual production disciplines, adapted to GPUs:

1. **Load-test with a real engine and real prompts** before you buy or reserve anything.
2. **Scale with traffic**, knowing that a new replica takes minutes to start.
3. **Watch the right signals**: queue length, KV cache use, time to first token and time per output token, not just CPU and error rate.
4. **Fail over**: route to another replica or to a hosted API when your fleet is overloaded or down.
5. **Treat model and engine updates as releases**, behind the eval gate from Project 5.

## Deep dive

**Load testing.** Replay a sample of real prompts (with their real lengths) against the engine at increasing request rates, and record TTFT, TPOT and end-to-end time at each rate. Plot them. Latency stays flat until the batch fills, then the queue grows and time to first token climbs steeply. The rate just before that knee, minus headroom, is one replica's capacity. Compare it with your planning model; if they differ by more than a little, trust the test and find out why.

**Cold starts.** A new replica must get a GPU, start the container, and load tens of gigabytes of weights before it can serve. That takes minutes, not seconds. So autoscaling must act early: keep a warm minimum for the base load, scale on leading signals such as queue length and KV cache use rather than on errors, and pre-pull images and weights onto fast local disks. For sudden spikes, overflow to a hosted API is often cheaper than keeping spare GPUs.

**Health and readiness.** A replica is ready only when the model is loaded and has answered a test prompt. The load balancer should send traffic only to ready replicas, and should prefer the least loaded one (engines expose their queue and batch size). Check the GPU too: a failing card may answer slowly or return garbage before it fails outright, so include a quick correctness check (a fixed prompt with a known answer) in the health check.

**What to monitor.** In addition to Module 5.4's signals:

- requests waiting in the queue, and how long the oldest has waited;
- KV cache use as a share of capacity, and **preemptions** (the engine evicting sequences to make room);
- TTFT and TPOT percentiles, split by prompt length;
- tokens per second per GPU, and GPU memory and utilisation;
- quality signals from Module 5.4, because a bad deploy can make answers worse without making them slower.

**Many fine-tunes, one base.** If you fine-tune per customer or per task (Phase 7) with LoRA adapters, engines such as vLLM can serve many adapters on one copy of the base model, loading them per request. That is far cheaper than a separate deployment per variant.

**Supply-chain hygiene.** Model files are code you run. Download weights only from sources you trust, prefer the `safetensors` format (it stores tensors only; older pickle-based files can execute code when loaded), record checksums, and scan container images like any other dependency (Module 5.5's supply-chain risk). Patch the engine; it is a network service exposed to your traffic.

**Updates are releases.** A new model version, a new quantization or a new engine version can change answers. Run the eval gate (Project 5), then roll out gradually with canaries and the ability to roll back (Module 6.4), comparing quality and latency between old and new on live traffic.

## Technical example

Find one replica's capacity from load-test results: the highest request rate whose p95 time to first token meets the target, then plan with headroom:

```python
import math

load_test = [  # requests per second, p95 time to first token (s), p95 time per output token (s)
    (2, 0.21, 0.018), (4, 0.24, 0.022), (6, 0.31, 0.027), (8, 0.52, 0.033),
    (10, 1.40, 0.038), (12, 4.80, 0.041),
]
TTFT, TPOT, peak, headroom = 1.0, 0.04, 12, 1.3

ok = [rps for rps, ttft, tpot in load_test if ttft <= TTFT and tpot <= TPOT]
capacity = max(ok)
replicas = math.ceil(peak * headroom / capacity)
print(f"one replica: {capacity} req/s before p95 TTFT passes {TTFT}s")
print(f"peak {peak} req/s with {headroom - 1:.0%} headroom -> {replicas} replicas")
print("knee between", capacity, "and", min(r for r, *_ in load_test if r > capacity), "req/s")
```

It prints:

```text
one replica: 8 req/s before p95 TTFT passes 1.0s
peak 12 req/s with 30% headroom -> 2 replicas
knee between 8 and 10 req/s
```

The latency stays flat to 6 requests a second and then climbs steeply. Planning at 8, the last rate that meets both targets, gives 2 replicas for the peak.

## Real-life scenario

An e-learning company autoscaled its self-hosted model on GPU utilisation above 80%. On the first day of term, traffic tripled in twenty minutes. Utilisation hit 100% at once, new replicas were requested, and each took nine minutes to download 40 GB of weights and load them. For those nine minutes queues grew and students waited over a minute for answers. The fix had three parts: scale on queue length, which rises before utilisation saturates; keep weights on local disks in the image; and overflow to a hosted API whenever the queue was longer than 30 seconds.

**What if** they had load-tested a cold start as well as steady traffic? The nine minutes would have been a number in the plan, and the overflow route would have existed before term began.

## Common mistakes

- Buying hardware on a spreadsheet without a load test with real prompts.
- Autoscaling on GPU utilisation or errors, which react too late.
- Health checks that pass before the model is loaded.
- No fallback route when the fleet is overloaded.
- Loading model files from unknown sources, or in formats that can run code.
- Updating the model or engine without the eval gate.

## Check yourself

1. How do you read one replica's capacity from a load test?
2. Why is autoscaling harder for GPU model servers than for web servers?
3. Name three signals you would alert on that a normal web service does not have.
4. What makes a model file safer to load, and why does it matter?
