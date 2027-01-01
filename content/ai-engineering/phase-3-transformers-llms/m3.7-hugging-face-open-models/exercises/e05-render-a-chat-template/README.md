# E05. Render a chat template by hand, once

**Scenario.** Lesson 3 says: never write a chat template by hand, use `apply_chat_template`. That is right for your product. But when an answer looks strange, you need to know what the template *should* have produced, character by character, and you need to read a template as easily as a recipe. So, once, you write two of them yourself as plain string formatting: the ChatML form that SmolLM2 and Qwen use, and the form of the Zephyr models shown in the Hugging Face documentation. Then you use them to find two typical bugs.

Only the Python standard library is needed. Messages are dictionaries with `role` (`system`, `user` or `assistant`) and `content`. Raise `ValueError` for any other role.

**Task.**

- `render_chatml(messages, add_generation_prompt=False, default_system=SMOL_SYSTEM)`: every message becomes `<|im_start|>` + role + a newline + content + `<|im_end|>` + a newline. If the first message is not a system message and `default_system` is not `None`, put a system message with `default_system` in front, as SmolLM2's template does. With `add_generation_prompt=True`, end with `<|im_start|>assistant` and a newline. `SMOL_SYSTEM` is given in the starter.
- `render_zephyr(messages, add_generation_prompt=False)`: every message becomes `<|` + role + `|>` + a newline + content + `</s>` + a newline. The generation prompt is `<|assistant|>` and a newline. No default system message.
- `overhead(messages, render)`: how many characters the template adds: the length of `render(messages, add_generation_prompt=True)` minus the total length of all contents. `render` is one of your two functions.
- `leaks(answer)`: the template markers that appear inside a model's **answer**, where none belongs: any of `<|im_start|>`, `<|im_end|>`, `<|system|>`, `<|user|>`, `<|assistant|>` and `</s>`. Returns them sorted, each once.

**Why this is a piece of the project.** In the project you give two models the same ten questions. Print the rendered prompt of one question for each model in your report, so that a reader can see the hidden system prompt and the format.

**What if** an answer contains `<|im_start|>user`? The model did not stop after its turn and started writing the next question itself. Usually the stop token is wrong, or the prompt was built without the template, so the model never saw where a turn ends.
