---
id: c03
title: Overload, backpressure and load shedding
minutes: 40
---

## In plain words

A popular restaurant on a Friday night has only so many tables and cooks. If the host lets everyone in, the kitchen falls behind, every meal comes late and cold, and people leave angry without eating. A good host says "sorry, we are full, come back in an hour" at the door, and keeps a table for the guests who booked. Load shedding is that host for your service. The thing to remember: a quick, polite "no" to some requests is kinder than a slow failure for everyone.

## Concept

Every service has a capacity: the number of requests it can handle per second before latency climbs. Above it, requests queue. A queue that grows faster than it drains means every request waits longer, more of them pass their deadline, users retry, and the load rises further. Throughput (useful answers per second) can drop to almost nothing while the servers are at 100% busy, doing work for users who have already given up. This is **overload**, and AI services meet it often: model calls are slow and expensive, and providers enforce rate limits.

Three defences:

- **Load shedding**: refuse some requests quickly and cheaply when near capacity, so the rest are served well. Amazon's Builders' Library article on load shedding makes the point that a refused request should cost as little as possible, and that requests can be prioritised.
- **Backpressure**: tell callers to slow down (a 429 or 503 with a `Retry-After`), and bound every queue so it cannot grow without limit.
- **Rate limits and quotas** per user or tenant, so one heavy caller cannot use the capacity of everyone else (Module 6.1).

## Deep dive

**Know your capacity.** Load test (Module 6.3) to find the throughput where latency starts to climb. For a service that calls a model provider, the provider's rate limits (requests and tokens per minute) are usually the real capacity. Set your shedding threshold below them, so you refuse gracefully before the provider refuses rudely.

**Prioritise.** Not all requests matter equally. A typical order: health checks from the load balancer (shedding them makes the load balancer think the server is dead), then users in the middle of a purchase or a conversation, then new conversations, then background jobs such as summaries, evaluations and re-indexing. When near capacity, shed from the bottom. Exercise 4 implements a token bucket that keeps a reserve for critical traffic.

**Shed early and cheaply.** Decide before doing expensive work: before retrieval, before the model call. Check the remaining deadline too: if a request has already waited in a queue past its deadline, drop it rather than compute an answer nobody will see.

**Bounded queues and the right order.** Unbounded queues turn overload into unbounded latency. Keep queues short. Under overload, serving the newest request first (LIFO) gives some users fast answers instead of giving everyone slow ones; some systems switch to it only when the queue is long.

**Autoscaling is not enough.** New instances take minutes to start (and longer for GPU servers, Module 6.3), and provider rate limits do not scale with your servers. Shedding protects you while scaling catches up.

**Graceful degradation under load.** Between "full answer" and "refused" there are cheaper modes: shorter answers, a smaller model, fewer retrieved documents, no tool calls, a cached answer. Switch to them automatically when load is high, with a feature flag (Module 6.4) to do it by hand during an incident.

**Tell clients what to do.** Return 429 or 503 with `Retry-After`. Make your own clients respect it, with backoff and jitter. A client that retries immediately on 429 is part of the overload.

## Technical example

Compare a server with no shedding and one that sheds, when 50 requests a second arrive and it can serve 20, each with a 5-second deadline:

```python
arrivals, capacity, deadline = 50, 20, 5.0
seconds = 10

queue, served_in_time, late = 0, 0, 0
for t in range(seconds):
    queue += arrivals
    done = min(queue, capacity)
    wait = (queue - done) / capacity               # how long the newest request still has to wait
    if wait <= deadline:
        served_in_time += done
    else:
        late += done
    queue -= done
print("no shedding:   in time", served_in_time, " too late", late, " still queued", queue)

served = min(arrivals, capacity) * seconds
print("with shedding: in time", served, " refused at once", (arrivals - capacity) * seconds)
```

It prints:

```text
no shedding:   in time 60  too late 140  still queued 300
with shedding: in time 200  refused at once 300
```

Without shedding, the server works just as hard but most of its answers arrive after users have given up, and the queue keeps growing. With shedding, the same capacity gives 200 timely answers and quick, honest refusals for the rest.

## Real-life scenario

A news site added an AI summary to each article. When a major story broke, traffic rose tenfold. The summary service queued every request, the model provider started returning 429s, the service retried them, and page loads waited on summaries that never came. The team changed three things: summaries became optional (the page loads without waiting for them), the summary service sheds requests beyond 80% of the provider's rate limit, and summaries for the most-read articles are cached. The next big story went unnoticed by the on-call engineer.

**What if** they had only added autoscaling? More servers would have sent more requests to a provider that was already rate limiting them. The bottleneck was the provider's quota, not their CPU. Shedding and caching fixed it; scaling would have made it worse.

## Common mistakes

- Unbounded queues, so overload becomes very slow failure for everyone.
- Shedding health checks, so the load balancer removes healthy servers.
- Expensive work before the decision to shed.
- Clients that retry immediately on 429.
- Counting on autoscaling to absorb spikes against a fixed provider quota.

## Check yourself

1. Why can throughput fall when a server is overloaded, even though it is 100% busy?
2. In what order would you shed requests for a support assistant, and why?
3. What does a 429 with `Retry-After` ask the client to do?
4. Name two ways to degrade an AI feature under load before refusing requests.
