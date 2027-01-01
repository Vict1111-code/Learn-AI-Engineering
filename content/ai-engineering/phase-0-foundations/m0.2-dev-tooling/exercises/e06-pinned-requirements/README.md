# E06. Is this environment the one in requirements.txt?

**Scenario.** Chidi set up the project's virtual environment, ran `pip freeze > requirements.txt`, and committed it. A week later Halima's model gives different numbers on her laptop. Before anyone blames the model, the team wants a check that reads `requirements.txt`, looks at what is really installed, and says exactly what differs.

**Task.** In `solution.py` write two functions.

1. `parse_requirements(text) -> dict[str, str]` returns `{name: version}` for a pinned requirements file.
   - Ignore blank lines, lines that start with `#`, and text after ` #` on a line. Ignore option lines that start with `-` (such as `-r dev.txt` or `--index-url ...`).
   - Every other line must be `name==version`, with optional spaces around `==`. An extra in square brackets (`uvicorn[standard]==0.30.1`) and an environment marker after `;` (`; python_version < "3.11"`) are allowed and left out of the result.
   - Normalise names the way pip does: lowercase, and every run of `-`, `_` and `.` becomes one `-` (`Scikit_Learn` and `scikit-learn` are the same package).
   - A line that is not pinned with `==` (`numpy>=1.26`, `pandas`) raises `ValueError` whose message contains the line number (1-based). The same package pinned twice to **different** versions raises `ValueError` too; the same version twice is fine.
2. `compare(required, installed) -> dict`. Both arguments are `{name: version}` dicts; names in `installed` may not be normalised yet. Return `{"missing": [...], "wrong": {name: (wanted, found)}, "extra": [...]}`, with normalised names and both lists sorted. `extra` lists installed packages that the file does not mention.

**Why this is a piece of the project.** The project's `requirements.txt` must be pinned. Run this over it in CI, and an unpinned line fails the build the day somebody adds it, not six months later when a new release changes a result.

**What if** you compared names without normalising them? `PyYAML` in the file and `pyyaml` in the environment would be reported as one missing and one extra package, and the real difference, a version, would be hidden in the noise.

**What if** a package is pinned but installed at another version? That is the most dangerous line of the report: everything imports, nothing crashes, and the numbers quietly change.

*Adapted from the 01 Edu subject [NumPy, exercise 0](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/numpy) (a virtual environment saved to requirements.txt), rewritten for this course.*
