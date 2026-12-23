# E03. One evening, many updates

**Scenario.** It is Tuesday, 19:00. The clinic's server is yours for one hour. The scanner of a company has sent a list with 140 lines, all in red, sorted by "severity". You want a different list: only programs that *you have*, only versions that are really too old, each program once, and the most urgent one at the top.

**The data.** `packages` is a dictionary: name and installed version. `advisories` is a list like this:

```text
{"id": "HC-2027-004", "package": "nginx", "fixed": "1.24.0-2ubuntu7.6", "published": "2027-01-11",
 "cvss": 7.5, "epss": 0.61, "known_exploited": True}
```

`today` is a `date`. `older(a, b)` is a function that says whether version `a` is older than `b`. (It is your E02. Here, the test gives it to you.)

**The house rule.** From the day of publication, there are this many days for the repair. The first line that fits counts:

| | Days |
| --- | --- |
| attackers use it now (`known_exploited`) | 2 |
| `cvss` at least 7.0 **and** `epss` at least 0.1 | 7 |
| `cvss` at least 7.0 | 30 |
| everything else | 90 |

**Task.** `todo(packages, advisories, today, older)` returns a list with one dictionary for each package that needs an update:

```text
{"package": "nginx", "installed": "1.24.0-2ubuntu7", "needs": "1.24.0-2ubuntu7.6",
 "ids": ["HC-2027-004", "HC-2027-009"], "due": "2027-01-13", "late": True}
```

- `needs` is the **newest** of the `fixed` versions that this package still lacks. One update repairs all of them.
- `ids` are the advisories that are still open for this package, sorted.
- `due` is the **earliest** of their dates. `late` is `True` if `due` is before `today`.
- The list is sorted by `due`, and then by the name of the package.

**Hints.** Collect first: for each advisory, skip it if the package is not installed, or not older. Then group by package. `date.fromisoformat(...) + timedelta(days=...)`. ISO dates can be sorted as text. The newest of several versions: go through them, and keep the one for which `older(best, this)` is true. `max()` would compare the texts, and you know since E02 what that means.

**What if** an advisory from last year is still open? It is late, by 300 days. This is not your fault, but now it is your first line.

**What if** the published date is wrong by a day? It does not matter much. That the list is *short* matters. People do short lists.

**This is a piece of the project.** It is the rule `old-software` of your audit program.
