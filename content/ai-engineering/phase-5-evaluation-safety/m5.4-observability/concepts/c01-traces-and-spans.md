---
id: c01
title: Traces and spans for AI applications
minutes: 50
---

## In plain words

A courier company can tell you where every parcel went: picked up at 9, sorted at 11, on the van at 12, delivered at 3. If a parcel is late, the record shows which stop held it up. A trace is that record for one request to your AI system: each step, when it started and ended, and what it cost. Steps sit inside other steps, like stops inside one journey. Remember this: to find where time and money went, follow one request step by step.

## Concept

Offline evals (Modules 5.1 to 5.3) tell you how the system behaves on questions you chose. **Observability** tells you how it behaves on the questions real users ask, while they ask them. It rests on three kinds of telemetry:

- **Logs**: individual events, such as "refund created for K-48213".
- **Metrics**: numbers aggregated over time, such as requests per minute or p95 latency.
- **Traces**: the full story of one request, made of **spans**.

A **span** is one timed unit of work: a model call, a tool call, a search. It has an id, a parent id, a start and end time, a name and attributes. A **trace** is every span that shares one trace id: the root span for the whole request, and its children, and their children. For an AI app, the trace of one conversation turn might look like this:

```text
request                      4,310 ms   route=delivery  prompt_version=v6
  retrieval.kb                 180 ms   index=kb-2026-12  n_results=4
  llm.step1                  2,160 ms   input_tokens=1,413  output_tokens=178
  tool.order_lookup            250 ms   status=ok
  llm.step2                  1,640 ms   input_tokens=1,702  output_tokens=95
```

One glance tells you where the time went, how many model calls were made, what they cost, and which prompt version, index and tools were involved.

## Deep dive

**Why traces matter more for AI than for ordinary services.** A normal web request follows a path the code fixed in advance. An agent decides its own path at run time: how many model calls, which tools, in what order. The same question can take two spans today and twelve tomorrow. Without traces you see only that latency and cost went up; with them you see the loop.

**What to record on every span.** OpenTelemetry, the open standard for telemetry, has **semantic conventions for generative AI**: agreed attribute names so that any tool can read your traces. The core ones on a model-call span:

- `gen_ai.request.model`, the model you asked for (and `gen_ai.response.model`, the one that answered);
- `gen_ai.usage.input_tokens` and `gen_ai.usage.output_tokens`;
- `gen_ai.response.finish_reasons`, such as `stop` or `length` (a truncated answer is a bug hiding in plain sight).

Span names follow the operation: `chat` for a model call, `execute_tool` for a tool call, `invoke_agent` for an agent run. The conventions also define metrics such as `gen_ai.client.operation.duration` and `gen_ai.client.token.usage`. They are still under active development, so pin the version your tools use.

**Add your own attributes.** The standard covers the model call. Your product needs more on the root span: route or intent, **prompt version**, user or tenant id (hashed if possible), retrieval index or config version, feature flags, and the user's feedback when it arrives. These are the attributes you will group by when something breaks. A prompt version on every trace turns "cost doubled on Wednesday" into "cost doubled for prompt v7" in one query.

**Content is opt-in, for good reason.** The GenAI conventions do not record prompts and completions by default; capturing them (`gen_ai.input.messages`, `gen_ai.output.messages`) is something you switch on, because they contain whatever users typed. When you do capture content, redact it first (lesson 3) and limit who can read it.

**How traces are collected.** In code, you wrap each unit of work in a span, by hand or through an instrumentation library that patches your model SDK or agent framework. Spans are exported over the OpenTelemetry protocol (OTLP) to a backend: a general one (such as Jaeger or a cloud provider's tracing) or an LLM-focused one (such as Langfuse, Arize Phoenix or LangSmith) that adds token and cost views, prompt management and evals on traces. Because the format is standard, you can switch backends without re-instrumenting.

**Sampling.** At high volume you may not keep every trace. **Head sampling** decides at the start (keep 10 percent at random); **tail sampling** decides at the end, so you can keep every trace that errored, was slow or got a thumbs-down, plus a random share of the rest. For AI apps, tail sampling is usually worth the effort: the interesting traces are the rare bad ones.

## Technical example

Rebuild a trace from flat span records, print it as a tree, and sum what it cost:

```python
spans = [
    {"id": "s1", "parent": None, "name": "request", "start": 0, "end": 14000, "attrs": {}},
    {"id": "s2", "parent": "s1", "name": "tool.order_lookup", "start": 40, "end": 10040, "attrs": {"status": "timeout"}},
    {"id": "s3", "parent": "s1", "name": "llm.step1", "start": 10120, "end": 12300,
     "attrs": {"input_tokens": 1200, "output_tokens": 150}},
    {"id": "s4", "parent": "s1", "name": "llm.step2", "start": 12350, "end": 13900,
     "attrs": {"input_tokens": 1300, "output_tokens": 90}},
]
kids = {s["id"]: [] for s in spans}
for s in sorted(spans, key=lambda s: s["start"]):
    if s["parent"]:
        kids[s["parent"]].append(s)

def show(span, depth=0):
    extra = ", ".join(f"{k}={v}" for k, v in span["attrs"].items())
    print(f"{'  ' * depth}{span['name']:<20} {span['end'] - span['start']:>6} ms  {extra}")
    for child in kids[span["id"]]:
        show(child, depth + 1)

show(spans[0])
tokens_in = sum(s["attrs"].get("input_tokens", 0) for s in spans)
tokens_out = sum(s["attrs"].get("output_tokens", 0) for s in spans)
print(f"cost ${tokens_in * 1e-6 + tokens_out * 5e-6:.5f}")
```

It prints:

```text
request               14000 ms  
  tool.order_lookup     10000 ms  status=timeout
  llm.step1              2180 ms  input_tokens=1200, output_tokens=150
  llm.step2              1550 ms  input_tokens=1300, output_tokens=90
cost $0.00370
```

The user waited 14 seconds, and 10 of them were one tool call timing out. No amount of prompt tuning would have helped.

## Real-life scenario

A legal-research assistant's average latency crept from 6 to 11 seconds over a month. The team had metrics but no traces, and argued for two weeks about whether the model provider had slowed down. After adding tracing with a prompt version and a retrieval config on each root span, the cause took one afternoon to find: a new "verify citations" step called the model once per citation, so answers with many citations made up to 15 model calls. They batched the citations into one call, and p95 latency fell from 19 to 7 seconds.

**What if** they had traced from day one? The step would have shown up as a fan of identical model spans in the first slow trace anyone opened.

## Common mistakes

- Logging only the final answer, so a slow or expensive request cannot be explained.
- No prompt version or config version on the root span, so you cannot group by the change that caused a problem.
- Turning on prompt and completion capture without redaction or access control.
- Inventing your own attribute names when standard ones exist, so tools cannot read them.
- Random sampling only, so the rare failing traces are thrown away.

## Check yourself

1. What is the difference between a span and a trace?
2. Name three attributes you would put on every root span of an AI request, and why.
3. Why are prompts and completions not captured by default in the OpenTelemetry GenAI conventions?
4. When is tail sampling better than head sampling?
