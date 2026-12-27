# E06. Who may change the recipe?

**Scenario.** Every night at two, the server makes a backup. It does this as root. The nephew says: "The script belongs to root, I have checked it." You nod, and look at the *folder*.

**The data.** `listing` is a text with one line for each file, made with `find ... -printf '%m %u %g %y %p\n'`:

```text
755 root root d /opt/backup
4755 root root f /usr/bin/passwd
640 root booking f /etc/booking/secret.env
```

The rights, the owner, the group, the kind (`f` file, `d` folder), and the path. A path can contain spaces.

**Task.** Write three functions. Each returns a sorted list of paths, without repetitions.

1. `changeable(listing, root_runs)`: `root_runs` is a list of programs that root starts. For each one, look at the file **and at every folder above it**, up to `/`. Return the places that somebody else than root can change:
   - the owner is not `root`, or
   - *others* may write, or
   - the *group* may write, and the group is not `root`.
   - A program or a folder that is **not in the listing** is also returned: you could not check it. (Or it does not exist, and then somebody may create it.)
2. `borrowed_crown(listing, allowed)`: all *files* with the setuid mark (a `4` in front, or `5`, `6`, `7`) whose path is not in `allowed`.
3. `open_secrets(listing, secrets)`: those of the paths in `secrets` for which *others* have any right at all, or that are missing in the listing.

**Hints.** `int("4755", 8)` makes a number from the rights. The masks: `0o002` others write, `0o020` group writes, `0o007` others may do anything, `0o4000` setuid. Rights can have three digits or four, and `int(..., 8)` does not mind. `line.split(" ", 4)` cuts only four times. `PurePosixPath(path).parents` gives all folders above.

**What if** a folder is like `/tmp`, where everybody may write, but cannot delete the files of others (`1777`)? Then you cannot replace an existing file. You report it all the same. A program that root runs has no business in `/tmp`.

**What if** you only checked the file? Example: `/opt/backup/backup.sh` is `755 root`, and `/opt/backup` is `777`. The nephew was right, and it did not help.

**This is a piece of the project.** The rules `root-runs`, `setuid` and `open-secret`.
