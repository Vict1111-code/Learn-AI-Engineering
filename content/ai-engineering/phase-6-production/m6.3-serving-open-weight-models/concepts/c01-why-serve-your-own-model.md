---
id: c01
title: Why serve your own model, and when not to
minutes: 45
---

## In plain words

Think of taking a taxi for each trip or buying your own car. If you drive every day, owning is cheaper per trip; if you drive twice a month, the car sits in the garage and still costs insurance and repairs. Owning also means you fix it when it breaks, at night, yourself. Some people buy a car because they do not want strangers driving their things around, whatever the price. The one thing to remember: your own model pays off only when it stays busy and you are ready to look after it.

## Concept

**Open-weight models** are models whose trained weights you can download and run yourself: families such as Llama, Mistral, Qwen, Gemma and DeepSeek, in sizes from about a billion parameters to several hundred billion. Running one yourself, rather than calling a provider's API, is a real option for many products. It is also a commitment that is easy to underestimate.

Reasons teams self-host:

- **Data control.** Prompts and replies never leave infrastructure you control. Some customers, contracts and regulations require it.
- **Cost at steady, high volume.** An API charges per token; your own GPUs cost the same per hour whether they are busy or not. When they are busy most of the time, the cost per token can be much lower.
- **Control of latency and availability.** No shared rate limits, no provider outage, and the model does not change or disappear without your say.
- **Customisation.** Fine-tuned variants (Phase 7), including many small adapters on one base model, served on your terms.

Reasons not to:

- **Idle GPUs cost money.** Traffic that peaks in office hours and falls at night leaves expensive hardware idle much of the day.
- **Operations.** Someone has to choose hardware, load-test, monitor, patch, upgrade the engine and the model, and be on call when a GPU fails at 3 a.m.
- **Quality.** The best hosted models may still be ahead of the best open models on your hardest tasks. Your eval set (Module 5.1) decides whether the open model is good enough, not a leaderboard.

There is a middle way: several providers host open-weight models for you and charge per token. You keep the freedom to move (the same weights run anywhere) without running GPUs yourself.

## Deep dive

**Open weights are not automatically open source.** Read the licence before you build on a model. Some use standard open-source licences such as Apache 2.0 or MIT. Others use custom licences that require attribution, forbid some uses, or set conditions for very large companies. The training data is usually not released either. Record the licence of every model you ship, as you would for any dependency.

**The break-even sum.** Compare:

- API: `requests × (input tokens × input price + output tokens × output price)`; grows with traffic.
- Self-hosted: `GPUs × hourly price × hours`, plus the engineering time to run it; fixed, sized for the **peak** plus headroom.

The break-even is the monthly traffic at which they match. Below it, the API is cheaper. Above it, self-hosting starts to win, if you can keep the GPUs busy. Utilisation is the hidden variable: a fleet sized for a peak of 12 requests a second, with an average of 4, is about a third busy before any headroom. Autoscaling (lesson 5), running batch jobs in quiet hours, and sharing GPUs between models all raise it.

**Hardware choice in one paragraph.** For a given model you need enough GPU memory for the weights plus the KV cache of every sequence you serve at once (lesson 2), enough memory bandwidth for fast decoding (lesson 3), and enough compute for reading long prompts. Data-centre GPUs with 80 GB or more of fast memory serve 8B to 70B models comfortably; smaller 24 GB cards suit small or heavily quantised models; a 70B model in 16-bit needs more than one 80 GB card.

**Make it swappable.** Put the self-hosted model behind the same model gateway (Module 6.1) and an OpenAI-compatible API, which most serving engines provide. Then you can route some traffic to it, compare quality and cost on real traffic, and fall back to the hosted API when your fleet is overloaded or down.

## Technical example

The break-even for Kora's traffic, using the project's illustrative prices:

```python
import math

api_per_request = (1200 * 0.60 + 250 * 2.40) / 1e6      # $ per request at the API's per-million-token prices
gpus, hourly, hours = 3, 2.50, 730                         # three 80 GB GPUs, always on
fixed = gpus * hourly * hours

break_even = math.ceil(fixed / api_per_request)
print(f"API: ${api_per_request:.5f} per request; GPUs: ${fixed:,.0f} a month")
print(f"break-even: {break_even:,} requests a month = {break_even / (730 * 3600):.2f} requests a second on average")
for avg_rps in (1, 2, 4, 8):
    monthly = avg_rps * 3600 * hours
    api = monthly * api_per_request
    print(f"average {avg_rps} req/s: API ${api:>9,.0f}  own GPUs ${fixed:,.0f}  -> {'API' if api <= fixed else 'self-host'}")
```

It prints:

```text
API: $0.00132 per request; GPUs: $5,475 a month
break-even: 4,147,728 requests a month = 1.58 requests a second on average
average 1 req/s: API $    3,469  own GPUs $5,475  -> API
average 2 req/s: API $    6,938  own GPUs $5,475  -> self-host
average 4 req/s: API $   13,876  own GPUs $5,475  -> self-host
average 8 req/s: API $   27,752  own GPUs $5,475  -> self-host
```

At Kora's average of 4 requests a second, three always-on GPUs cost about 40% of the API bill. At one request a second, the API is cheaper. These numbers ignore the people who run the GPUs, which can change the answer for a small team.

## Real-life scenario

A health-records startup moved its summarisation feature from a hosted API to a self-hosted 8B model so patient notes would never leave its cloud account. The privacy goal was met at once. The cost goal was not: traffic came almost entirely between 8 a.m. and 6 p.m. on weekdays, the two GPUs ran around the clock, and the monthly bill was higher than the API's had been. They added a schedule that scaled down to one GPU at night and at weekends, moved a nightly re-summarisation job into those hours, and reached the cost they had planned three months later than promised.

**What if** they had done the break-even sum with their real hourly traffic rather than the daily average? They would have planned the night-time scaling from the start, or kept the API for overflow and sized the fleet for the base load.

## Common mistakes

- Comparing the API's cost with the GPUs' cost at 100% utilisation.
- Forgetting the engineering and on-call time that self-hosting needs.
- Choosing a model from a leaderboard instead of your own eval set.
- Not reading the model's licence.
- Hard-wiring the self-hosted model so there is no fallback when it is down.

## Check yourself

1. Give two good reasons to self-host and two good reasons not to.
2. Why does the break-even depend on utilisation, and what raises utilisation?
3. What is the difference between open weights and open source?
4. How would you move traffic to a self-hosted model gradually and safely?
