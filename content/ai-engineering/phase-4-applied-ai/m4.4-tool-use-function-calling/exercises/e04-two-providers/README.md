# E04. One tool list, two providers

**Scenario.** Your company uses OpenAI's Responses API for one product and Anthropic's Messages API for another, and wants one set of tool definitions and one tool loop for both. You write the small adapter that translates tool definitions, reads tool calls out of each provider's response, and builds the tool-result messages each provider expects. The shapes below are the real ones, reduced to the fields that matter here.

Only the Python standard library is needed.

**Task.** A neutral tool is `{"name", "description", "schema"}`. A neutral call is `{"id", "name", "args"}` with `args` a dict. A neutral result is `{"id", "content": str, "is_error": bool}`.

- `to_openai(tools)`: a list of `{"type": "function", "name", "description", "parameters": schema, "strict": True}`.
- `to_anthropic(tools)`: a list of `{"name", "description", "input_schema": schema}`.
- `calls_from_openai(response)`: `response["output"]` is a list of items. Items with `type == "function_call"` have `call_id`, `name` and `arguments` (a JSON string). Return neutral calls in order; other items (such as `"message"` or `"reasoning"`) are skipped. Arguments that are not valid JSON raise `ValueError` naming the call id.
- `calls_from_anthropic(response)`: `response["content"]` is a list of blocks; blocks with `type == "tool_use"` have `id`, `name` and `input` (already a dict). Return neutral calls in order.
- `results_for_openai(results)`: a list of input items `{"type": "function_call_output", "call_id", "output"}`. OpenAI has no error flag here, so an error result's output is prefixed with `"ERROR: "`.
- `results_for_anthropic(results)`: one user message `{"role": "user", "content": [...]}` holding `{"type": "tool_result", "tool_use_id", "content", "is_error"}` blocks, in order.
- `done(provider, response)`: `True` when the response has no tool calls. For Anthropic, also `False` whenever `stop_reason == "tool_use"`.

**What if** you forgot that OpenAI sends arguments as a JSON **string** while Anthropic sends a parsed object? Your loop would pass a string where a dict is expected, and every tool call through one provider would fail. Adapters are where these differences live, so the rest of your code never sees them.
