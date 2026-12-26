# E02. What did the scanner touch?

**Scenario.** A quiet site's access log is in front of you. A customer reads a few real pages. A scanner asks for many paths quickly, most of which do not exist and return 404 (lesson 2). You want the sources that are clearly guessing.

**Task.** Write `scanners(log, threshold=3)`.

- `log` is a list of `(source, path, code)` rows. `code` is an HTTP status like `200` or `404`.
- Count, per source, how many rows returned `404`.
- Return the sorted list of sources whose 404 count is **at least** `threshold`.

**Hints.** Count only the 404s, grouped by source. A `collections.Counter` or a dict does it. Return the sources sorted, so the result is stable.

**What if** you counted every request, not only the 404s? A busy, ordinary customer would look like a scanner. It is the *misses* that mark the guessing.

**This is a piece of the project.** Reading recon out of logs is step one of noticing anyone at all.
