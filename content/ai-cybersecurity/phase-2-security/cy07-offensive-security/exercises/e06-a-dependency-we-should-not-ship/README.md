# E06. A dependency we should not ship

**Scenario.** Your app is mostly other people's code. A build check compares every installed library and its exact version against a list of known-bad ones, and fails the build on a match (lesson 5). The version matters: the weakness is usually in *one* version, and the upgrade is the fix.

**Task.** Write `problems(installed, advisories)`.

- `installed` is a dict of `name -> version`, e.g. `{"flask": "3.1.0"}`.
- `advisories` is a dict keyed by the tuple `(name, version)`, mapping to a short note string.
- Return a sorted list of `(name, version, note)` tuples, one for each installed package whose **exact** `(name, version)` appears in `advisories`.
- Sort by name, then version.

**Hints.** Walk `installed.items()`, look up `(name, version)` in `advisories`, and keep the ones that are found. `sorted(...)` on the result tuples orders them by name then version for free.

**What if** you matched on the name alone and ignored the version? You would flag a package you had already upgraded to a safe version, cry wolf, and teach the team to ignore the check. The advisory is about one version, so the match must be too.

**This is a piece of the project.** Shipping a known-bad library is a finding like any other, and this is how you catch it.
