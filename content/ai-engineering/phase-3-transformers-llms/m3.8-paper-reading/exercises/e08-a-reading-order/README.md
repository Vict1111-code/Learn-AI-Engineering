# E08. A reading order

**Scenario.** The connections file of your project starts with a reading order. A friend preparing for an AI job in Lagos asks for the same: "Which paper first?" The rule is simple: read a paper after the papers it builds on. Among the papers you may read next, take the oldest first, and break ties by title. You write the tool, and use it on the seven papers of this module (and on any list you make later).

Only the Python standard library is needed.

**The data.** `papers` maps a short name to `{"year": int, "builds_on": [names]}`.

**Task.**

- `missing(papers)`: the sorted list of names that some paper builds on but that are not in `papers`.
- `reading_order(papers)`: a list of all names. A paper comes only after everything it builds on. Each time, from the papers whose prerequisites are all read, take the one with the smallest `(year, name)`. Raise `ValueError` if a name is missing, or if the papers build on each other in a circle, so that no order exists.
- `depth(papers, name)`: the length of the longest chain of prerequisites below `name`: `0` for a paper that builds on nothing, otherwise `1 +` the largest depth among its prerequisites.
- `leads_to(papers, name)`: the sorted list of all papers that build on `name`, directly or through others.

**Why this is a piece of the project.** `notes/README.md` needs a reading order and connections between the papers. Put your seven papers into this tool with the links you believe in, and explain each link in one sentence.

**What if** two papers each say the other one inspired it? Then there is a circle, and no order exists. That happens with papers written at the same time. You decide which one to read first, and say why.
