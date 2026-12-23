---
id: c02
title: The command line
minutes: 50
---

## Concept

The **command line** lets you control a computer by typing instead of clicking. The program that reads what you type is called a **shell**. On most Linux computers that shell is **bash**.

Every command has the same shape:

```bash
ls -l notes
```

- `ls` is the **command**: what to do (list).
- `-l` is an **option**: how to do it (long format, with details).
- `notes` is the **argument**: what to do it to.

A verb, a manner and an object, like a short sentence. Once you see that shape, you can read almost any command, including ones you have never met.

Why learn it when a mouse works? Three reasons. Most servers have no screen or mouse at all. A command can be saved, repeated and shared exactly. And almost every security tool you will use in this course is run this way.

## Deep dive

**Where am I?** The shell is always *in* some folder, called the **working directory**. The prompt usually shows it. `~` means your home folder and `$` means "I am ready". `pwd` prints the full location.

**Paths.** A path is the address of a file. An **absolute** path starts at the very top with `/`, for example `/home/student/notes/day1.txt`. It means the same thing wherever you are. A **relative** path starts from where you are now, for example `notes/day1.txt`. Two short names help: `.` is the current folder and `..` is the one above.

| Command | What it does |
| --- | --- |
| `pwd` | print where I am |
| `ls`, `ls -l`, `ls -a` | list; with details; including hidden files |
| `cd notes`, `cd ..`, `cd` | go into; go up; go home |
| `mkdir -p a/b/c` | make folders, including missing ones on the way |
| `touch f.txt` | make an empty file |
| `cp a b`, `cp -r dir copy` | copy a file; copy a whole folder |
| `mv a b` | move or rename |
| `rm f`, `rm -r dir` | delete a file; delete a folder. **There is no recycle bin** |
| `cat f`, `head f`, `tail f` | show all; the first 10 lines; the last 10 lines |
| `man ls` | the manual. Press `q` to leave it |

**How the shell reads a line.** It splits what you typed at the spaces. The first word is the program; the rest are handed to it. This one fact explains many beginner problems. `rm my notes.txt` does not delete a file called "my notes.txt". It tries to delete two files, `my` and `notes.txt`. Put the name in quotes: `rm "my notes.txt"`.

**Wildcards.** `*` means "anything", so `*.txt` is every name ending in `.txt`. The *shell* replaces the star with the matching names before the command starts. `rm *.txt` never sees a star. It sees a list of files. So test a wildcard with `ls` before you use it with `rm`.

**Where commands come from.** When you type `ls`, the shell looks through a list of folders called `PATH` and runs the first match. `which ls` shows you which one. Attackers know this: if they can put a fake `ls` in a folder that is searched first, you will run theirs.

**Saving output.** `>` sends output to a file and **replaces** whatever was there. `>>` **adds** to the end. Mixing them up destroys files.

**Hidden files.** Names that start with a dot are hidden from plain `ls`. Settings live there, and so do things people want to hide. Investigators always use `ls -a`.

## Technical example

This builds a small case folder, then shows what is in it.

```bash
mkdir -p case/logs case/notes
echo "Clinic called at 09:10" > case/notes/timeline.txt
echo "Collected login log" >> case/notes/timeline.txt
cat case/notes/timeline.txt
ls case
```

It prints:

```text
Clinic called at 09:10
Collected login log
logs
notes
```

Now the difference between `>` and `>>`, which matters more than it looks:

```bash
echo "first note" > notes.txt
echo "second note" > notes.txt
cat notes.txt
```

It prints:

```text
second note
```

The first note is gone. Nothing warned you.

And quoting:

```bash
touch "patient list.txt"
ls patient list.txt 2>/dev/null || echo "not found: the shell saw two names"
ls "patient list.txt"
```

It prints:

```text
not found: the shell saw two names
patient list.txt
```

## Real-life scenario

A school secretary has 1,200 student photos in one folder. They must be sorted into folders by class, and each filename starts with the class: `SS1-ada.jpg`, `SS2-bola.jpg`. By hand, that is an afternoon of dragging and at least a few mistakes. On the command line:

```bash
mkdir SS1 SS2
touch SS1-ada.jpg SS1-chi.jpg SS2-bola.jpg
mv SS1-*.jpg SS1/
mv SS2-*.jpg SS2/
ls SS1
```

It prints:

```text
SS1-ada.jpg
SS1-chi.jpg
```

Four commands, and they take the same time for three photos or three thousand.

*What if she types `rm -r SS1 /` instead of `rm -r SS1/`?* One stray space. The shell sees two things to delete: the folder SS1, and `/`, which is the entire computer. Modern Linux refuses to delete `/`, but not every folder has that protection. Read a delete command twice before you press Enter.

*What if an investigator writes notes into the evidence folder with `>` and hits an existing filename?* Original evidence is overwritten and cannot be trusted any more. That is why you copy evidence first and work only on the copy.

*What if a tutorial online tells you to paste a long command that starts with `curl` and ends with `| bash`?* It downloads a program and runs it at once, with your rights, before you have read it. Download it, read it, then decide.

## Common mistakes

- Forgetting that names are case-sensitive on Linux: `Notes` and `notes` are different.
- Spaces in filenames without quotes.
- `>` where you meant `>>`.
- Running `rm` with a wildcard you did not test with `ls`.
- Pasting commands you cannot explain.

## Check yourself

1. In `cp -r evidence backup`, name the command, the option and the arguments.
2. You are in `/home/student/case/logs`. What does `cd ../notes` do?
3. Why does `rm *.log` never "see" a star?
4. What is the difference between `echo hi > a` and `echo hi >> a`?
5. How do you list files whose names begin with a dot, and why would an investigator want to?

## Sources

Composed from MIT's *Missing Semester* (lecture on the shell), *The Linux Command Line* by William Shotts (parts one and two), and the GNU coreutils manual.
