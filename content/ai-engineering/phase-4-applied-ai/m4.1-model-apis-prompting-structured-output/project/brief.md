# Project: A Provider-Agnostic Model Client You Can Trust

## The real problem

Every AI feature you build from now on calls a model. If each feature calls the provider's SDK directly, each one handles errors differently, nobody knows what anything costs, and changing providers means changing every feature. Teams solve this with one small, well-tested client that all features use. You build that client now, and you will use it in every later module.

## What you build

A Python package `llmclient` (any name is fine) in your repository.

### Part A: one interface, two providers

- A provider-neutral request: system text, a list of messages, the model name, an output limit, and optional settings.
- A provider-neutral reply: the text, the stop reason in your own words (`done`, `length`, `refused`, `other`), the normalized usage of E02, the model, the provider's request id and the latency.
- Two adapters: OpenAI's Responses API and Anthropic's Messages API. A third adapter for any OpenAI-compatible server (for example a local model) is a bonus.
- The model name and prices come from a config file, never from the code. Keys come from environment variables only.

### Part B: reliability

- Retries as in E01, with your own budget, and the SDKs' own retries switched off (`max_retries=0`) so they do not multiply.
- A timeout on every call.
- Clear exceptions for the caller: one class for "try again later", one for "your request is wrong", one for "refused".

### Part C: structured output

- `client.structured(request, Model)` returns a validated Pydantic object.
- It uses the provider's structured outputs where available, still validates with Pydantic and an optional business-rule check, and repairs at most twice as in E03.
- It reports how many calls it needed.

### Part D: logging and cost

- One JSON line per call: time, provider, model, prompt id (as in lesson 5), latency, stop reason, normalized usage, cost, number of retries, and the outcome.
- **Never** log keys. A test must prove it: put a fake key in the environment, make calls, and check that the log does not contain it.
- A short script that reads the log and prints the calls, tokens, cost and cache hit rate per prompt id.

### Part E: tests

- Unit tests with `fake_provider.py` from the project files: retries and their limits, every error class, repair, the stop reasons, usage and cost for both providers' usage shapes, and the key-redaction test.
- At least **10 prompt regression tests** on recorded answers, as in E04, for at least two prompts.
- Tests must run without the network: `pytest` passes with no API key set.

### Part F: a short real run

If you have an API key, or a local model behind an OpenAI-compatible server: run 50 real requests of one structured task through your client and report the share valid on the first try, after repair, and failed, the median and 95th-percentile latency, and the total cost. If you have neither, run the same report on the fake provider and say so. Both are acceptable; an honest report is required.

## Out of scope

Tool calling (Module 4.4), agents (Module 4.5), and any web framework. A small command-line demo is enough.

## Hints

- Write the provider-neutral types first, then the fake provider tests, then the real adapters.
- Keep each adapter small: it only translates requests and replies, and maps errors.
- Record real answers once into a file for your regression tests, and re-record on purpose.
- A model name in a test is a smell: tests use the fake provider.
