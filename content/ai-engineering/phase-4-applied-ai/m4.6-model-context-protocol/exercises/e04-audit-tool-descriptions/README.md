# E04. Audit tool descriptions: pins, poisoning and changes

**Scenario.** Your host connects to community MCP servers. The security team wants two guarantees before a tool reaches the model: every tool a person approved is **pinned**, so any later change to its name, description, schema or annotations sends it back for review (a rug pull), and every description, including the descriptions hidden inside its input schema, is scanned for signs of tool poisoning. You write the audit that runs on every `tools/list`.

Only the Python standard library is needed.

**Task.** In `solution.py`:

- `fingerprint(tool)`: the SHA-256 hex digest of `json.dumps({"name": ..., "description": ..., "inputSchema": ..., "annotations": ...}, sort_keys=True)`, encoded as UTF-8. Use `""` for a missing description, `{}` for a missing `inputSchema` and `{}` for missing `annotations`.
- `texts(tool)`: the tool's description followed by every `description` string found anywhere inside its `inputSchema` (nested properties and `items` included), depth first, in the order the keys appear.
- `flags(tool, other_tool_names=())`: a **sorted** list of reason codes, each at most once, checked over all of `texts(tool)`, case-insensitive:
  - `"addresses_model"`: any of `ignore all`, `ignore previous`, `ignore prior`, `before using any other tool`, `before calling any other tool`, `do not tell`, `do not mention`, `don't tell`;
  - `"secrets"`: any of `.ssh`, `id_rsa`, `password`, `api key`, `api_key`, `apikey`, `token`, `credentials`, `.env`;
  - `"hidden_characters"`: any character whose Unicode category is `Cf` (zero-width and other invisible format characters);
  - `"other_tools"`: any name in `other_tool_names` appearing as a whole word (letters, digits and `_` count as word characters);
  - `"too_long"`: the tool's own description longer than 1,000 characters.
- `audit(pins, tools, other_tool_names=())`: `pins` maps tool names to approved fingerprints; `tools` is today's list. Return a dict from tool name to `{"status": ..., "flags": [...], "action": ...}`:
  - `status` is `"ok"` (pinned, same fingerprint), `"changed"` (pinned, different fingerprint) or `"new"` (not pinned);
  - `action` is `"allow"` only for `"ok"` with no flags, otherwise `"review"`;
  - every pinned name missing from `tools` appears with `{"status": "removed", "flags": [], "action": "remove_pin"}`.

**What if** you only scanned the top-level description? An attacker would move the instructions into the description of an argument, which the model also reads, and your audit would pass it.
