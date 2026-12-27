# E02. Version numbers from commit messages

**Scenario.** Every release of the AI service gets a version number, and the container image gets the same tag plus the commit, so anyone can tell exactly what is running and roll back to a known version. Your team writes commit messages in the **Conventional Commits** style (`feat: ...`, `fix: ...`), and you compute the next **semantic version** from them instead of arguing about it.

Only the Python standard library is needed (`re`).

**Task.** In `solution.py`. A version is a string `"MAJOR.MINOR.PATCH"`.

- `bump(version, level)`: `level` is `"major"`, `"minor"` or `"patch"`. Major resets minor and patch to 0; minor resets patch to 0.
- `level_for(message)`: the release level one commit message asks for, from its first line and body:
  - `"major"` if the type is followed by `!` (as in `feat!:` or `fix(api)!:`), or the message contains a line starting `BREAKING CHANGE:`;
  - `"minor"` for type `feat`;
  - `"patch"` for type `fix` or `perf`;
  - `None` for anything else (`docs`, `chore`, `test`, or a message that does not follow the style).
  The type is the word before the optional `(scope)` and the colon, in lower case letters.
- `next_version(current, messages)`: bump by the highest level any message asks for; return `current` unchanged if none asks for a release.
- `image_tag(version, sha)`: `"v" + version + "-" + the first 7 characters of sha`.

**What if** images were only tagged `latest`? Two servers could run different code under the same name, and "roll back to the previous version" would have no previous version to point at.
