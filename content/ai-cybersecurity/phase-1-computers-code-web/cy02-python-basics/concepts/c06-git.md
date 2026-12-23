---
id: c06
title: Git, so you can always go back
minutes: 50
---

## Concept

You have seen this folder: `report.py`, `report2.py`, `report_final.py`, `report_final_REAL.py`. Nobody knows which one works.

**Git** keeps every version of your work in one folder, with a note about what changed and when. Each saved version is called a **commit**. You can look at any of them, compare them, and go back.

Think of a photo album of your project. Working on a file changes the real scene. A commit takes a photo. If you break something tomorrow, the photo is still there.

**GitHub** is a website that keeps a copy of the album. Git works on your own computer without it. GitHub makes it safe from a stolen laptop, and lets others see it.

## Deep dive

Git runs in a real Linux terminal, so do this lesson in the codespace, WSL or virtual machine that you used for the first project.

**Three places.** Most confusion about Git comes from not knowing these:

```text
your files   --git add-->   the waiting area   --git commit-->   the album   --git push-->   GitHub
```

- `git add` chooses what goes into the next photo.
- `git commit` takes it.
- `git push` sends the album to GitHub.

Why a waiting area? You may have changed four files for two different reasons. It lets you make two clear commits and not one confusing one.

**The first time**, tell Git who you are:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

This email becomes public with your commits. GitHub can give you a private address to use here: look in your GitHub settings, under *Emails*.

**The daily routine.** Learn these six and you can work:

| Command | Question it answers |
| --- | --- |
| `git status` | what is going on? Use it all the time |
| `git diff` | what exactly did I change? |
| `git add logreader.py` | put this file in the next commit |
| `git commit -m "message"` | save it, with a note |
| `git log --oneline` | what have I done so far? |
| `git push` | send it to GitHub |

**Good messages.** Finish this sentence: *"This commit will…"*

- Good: `Skip blank lines in the log`, `Fix wrong address when the username contains "from"`
- Useless: `update`, `fix`, `asdf`, `final`

**Small and often.** Commit when one small thing works. Not once at the end of the day with everything in it. When something breaks, you want to find the one small step that broke it.

**Going back.** There are different kinds of "back", and each has its own command:

| You want to | Do |
| --- | --- |
| throw away changes in a file that you have not committed | `git restore logreader.py` |
| *look* at an old version, then return | `git switch --detach 3f2a91c`, and then `git switch -` |
| bring back an old version of one file | `git restore --source=3f2a91c logreader.py`, then commit |
| undo one commit by making a new, opposite one | `git revert 3f2a91c` |

`3f2a91c` stands for the short code of a commit, from `git log --oneline`. `git restore` on a file throws your changes away for ever, because they were never in the album. Run `git diff` first.

**`.gitignore`** is a list of files that Git should never save: results that you can make again, big data, and above all **secrets**.

**What must never go in.** Passwords, API keys, private keys, `.env` files, and real people's data. And this is the part that people learn the hard way: **deleting a secret in a new commit does not remove it.** The old photo is still in the album. Anyone can turn back the page.

## Technical example

Make a small project, break it, and bring it back. Type this in your real terminal:

```bash
mkdir gitlab && cd gitlab
git init
echo 'print("version 1")' > tool.py
git add tool.py
git commit -m "Print the version"
echo 'print("version 2")' > tool.py
git add tool.py
git commit -m "Move to version 2"
echo 'print("oops' > tool.py
python3 tool.py
git diff
git restore tool.py
python3 tool.py
git log --oneline
```

`python3 tool.py` first stops with a `SyntaxError`, because a quotation mark and a bracket are missing. `git diff` shows the damage: a line with `-` was removed, and a line with `+` was added.

```text
-print("version 2")
+print("oops
```

After `git restore tool.py`, the program prints `version 2` again. And `git log --oneline` shows your two commits, the newest first. The codes at the start will be different on your computer:

```text
b81c0d4 Move to version 2
5e0fa12 Print the version
```

Now the exercise for this lesson: make **three more** commits, so that you have five. Then look at the second one with `git switch --detach`, run the program, and return with `git switch -`. When you can do that without looking at this page, you will never be afraid to change your code again.

**Put it on GitHub.** Create an *empty* repository on github.com, and then follow the three lines that GitHub shows you under "push an existing repository". In a codespace this is already done for you: `git push` is enough.

## Real-life scenario

A student builds a website for a church. It sends text messages through a paid service, so the code contains a secret key. On a Friday evening he pushes everything to a public GitHub repository, so that a friend can help.

On Saturday he notices the key. He deletes the line, commits "remove key", and pushes. He feels safe.

On Monday the church receives a bill for thousands of messages that nobody there sent. Automatic programs read new public code all day long, looking for exactly this. They found the key within a short time on Friday. And even on Sunday, anybody could still find it by opening the commit from Friday.

*What should he have done on Saturday?* **First, cancel the key** at the message service and create a new one. That takes one minute, and it makes every copy of the old key useless. Cleaning the history comes later, and matters much less. A secret that was public for one minute is no longer a secret.

*What if the key had been in a file called `.env`, with `.env` in `.gitignore`?* Git would never have saved it. The code reads the key from that file, and each person has their own.

*What if the repository had been private?* Better, but not safe. Friends join, laptops are stolen, and repositories are made public later by someone who has forgotten what is inside.

*And what if he had never used Git, to avoid the risk?* Then the day he broke the website, there would have been nothing to go back to. The answer is not to avoid the tool. It is to know what never goes in.

## Common mistakes

- `git add .` without looking at `git status` first. This is how secrets and rubbish get in.
- One huge commit at the end.
- Messages that say nothing.
- Deleting a secret and thinking that it is gone.
- Making a new folder for each version, inside a Git project.
- Being afraid of Git after one confusing message. Read it. `git status` usually tells you what to do next.

## Check yourself

1. What are the three places, and which command moves work from one to the next?
2. Write a good commit message for "the program crashed on empty files and now it does not".
3. You changed a file and broke it, and did not commit. How do you get the last good version back?
4. You pushed a password to a public repository two minutes ago. What do you do *first*, and why?
5. Why are eight small commits better than one big one, for you and for the person who checks your project?

## Sources

Composed from *Pro Git* by Scott Chacon and Ben Straub (chapters 1 and 2), the Git reference manual, and GitHub's documentation on removing sensitive data from a repository and on commit email addresses.
