---
id: c04
title: Permissions
minutes: 50
---

## Concept

Every file on Linux has an **owner** and a **group**, and three sets of rights: one for the owner, one for the group, and one for everybody else.

```text
-rwxr-x---
 └┬┘└┬┘└┬┘
owner group others
```

- `r` : read
- `w` : write (change)
- `x` : execute (run it as a program)
- `-` : this right is missing

So `rwxr-x---` says: the owner can read, change and run it. The group can read and run it. Everyone else gets nothing.

Think of a hostel. The owner of a room has the key and can change what is inside. Roommates (the group) may enter. People in the street (others) may not. The rule is on the door, and it is the *building* that enforces it, not politeness.

## Deep dive

**The number form.** Each right has a value: `r` is 4, `w` is 2, `x` is 1. Add them up for each set.

| Text | Sum | Number |
| --- | --- | --- |
| `rwx` | 4+2+1 | 7 |
| `rw-` | 4+2 | 6 |
| `r-x` | 4+1 | 5 |
| `r--` | 4 | 4 |
| `---` | 0 | 0 |

`rwxr-x---` is `750`. The ones you will meet most:

| Number | Good for |
| --- | --- |
| `600` | private files: keys, patient records, passwords |
| `644` | files everybody may read, such as a public web page |
| `700` | private folders and private scripts |
| `755` | programs and folders everybody may use |
| `777` | almost never. Everyone can change it |

**Changing rights.** `chmod 640 report.txt` sets all three at once. `chmod o-r report.txt` removes read from others and leaves the rest alone. The letters are `u` (owner), `g` (group), `o` (others) and `a` (all).

**Folders are different, and this surprises everyone.** For a folder:

- `r` lets you list the names inside.
- `x` lets you *enter* and reach the files.
- `w` lets you **create and delete** files inside.

So who can delete a file? Not the person who can write to the *file*, but the person who can write to the *folder*. A read-only file in a folder that everyone can write to can still be deleted, and replaced with a fake one.

**Only one set applies to you.** Linux checks in order: are you the owner? Then the owner's rights apply, and it stops. Otherwise, are you in the group? Otherwise you are "others". An owner with no read right cannot read their own file, even when others can.

**Special bits.** On a program, **setuid** (shown as `s` in place of the owner's `x`, or a leading 4 as in `4755`) means "run with the rights of the *owner* of this file, not of the person who started it". The `passwd` command needs it: you must be able to change your own password, but only root may write to the password file. It is useful, and it is a favourite target: a mistake in a setuid-root program can give any user full control. `find / -perm -4000` lists them all, and both attackers and defenders run it. On a shared folder, the **sticky bit** (`1777`, as on `/tmp`) means you may delete only your own files.

**Root ignores all of this.** Permissions protect you from other users. They do not protect you from someone who has become root, or who takes the disk out and puts it in another computer. For that you need encryption, which is in Module 4.

## Technical example

```bash
echo "Ada O. - blood group O+" > patient.txt
chmod 644 patient.txt
ls -l patient.txt | cut -c1-10
chmod 600 patient.txt
ls -l patient.txt | cut -c1-10
stat -c '%a %n' patient.txt
```

It prints:

```text
-rw-r--r--
-rw-------
600 patient.txt
```

Before, every account on that computer could read it. After, only the owner can.

Now the search that finds this problem everywhere at once. `-perm /004` means "others have the read right".

```bash
mkdir -p records public
echo secret > records/ada.txt
echo hello > public/hours.txt
chmod 644 records/ada.txt public/hours.txt
find . -type f -perm /004 | sort
```

It prints:

```text
./public/hours.txt
./records/ada.txt
```

The tool cannot know which one is wrong. Opening hours *should* be readable. A patient record should not. **You** know what the files mean, and that judgement is the job.

And here is the folder surprise. The file is read-only, and it is deleted anyway:

```bash
mkdir shared
echo "original" > shared/price-list.txt
chmod 444 shared/price-list.txt
rm -f shared/price-list.txt
echo "changed" > shared/price-list.txt
cat shared/price-list.txt
```

It prints:

```text
changed
```

## Real-life scenario

A small clinic keeps patient notes on one shared computer. The receptionist, two nurses and a part-time cleaner who sometimes prints documents all have accounts. The notes are set to `644` because "that is what it does by default". Nobody attacked anything. But anyone with an account can read who has which illness.

One week later a patient hears about her own diagnosis at the market. The clinic has lost her trust, and in many countries it has broken a data protection law. Two commands would have prevented it: `chmod 700` on the folder and `chmod 600` on the files.

*What if the nurses need access too?* Do not open it to everyone. Put them in a group, give the group the folder, and use `770` for the folder and `660` for the files. The cleaner's account is still outside.

*What if someone gets tired of "Permission denied" and runs `chmod -R 777` on everything?* The message goes away, and so does every wall in the building. Any account can now read, change and replace any file, including scripts that root runs at night. Someone edits one of those, and by morning they are root. This is one of the most common ways that practice machines, and real ones, are taken over.

*What if you lock a folder with `600` instead of `700`?* Without `x` you cannot enter it. You would be shut out of your own folder, and you would think the files are gone.

## Common mistakes

- `chmod 777` to make an error go away.
- Protecting the file and forgetting the folder.
- Using `600` on a folder, or `700` on every file so that documents become "programs".
- Thinking permissions protect a stolen laptop.
- Running `chmod -R` from the wrong folder. Check with `pwd` first.

## Check yourself

1. Write `rw-r-----` as a number, and say who can do what.
2. A file is `444` inside a folder that is `777`. Can a stranger with an account destroy it? How?
3. Why does the `passwd` program need setuid, and why is setuid risky?
4. Which command lists every file under `records/` that others can read?
5. Your colleague fixed "Permission denied" with `chmod -R 777`. What would you say, and what would you do instead?

## Sources

Composed from the GNU coreutils manual (*File permissions*), the Linux manual page `chmod(1)`, and *The Linux Command Line* by William Shotts (chapter on permissions).
