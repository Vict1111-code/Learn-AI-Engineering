---
id: c01
title: Git as a safety net, and the pull request workflow
minutes: 45
---

## In plain words

Think of Git as a notebook from which no page is ever torn out. Every save is a dated page with a short note that says what changed and why. A branch is a bookmark, so you can try an idea on side pages while the main pages stay clean. A pull request is asking a colleague to read your side pages before they are copied into the main notebook. The one thing to remember: main always works, and every change arrives through a small branch and a review.

## Concept

Git records the history of a project as a chain of **commits**. A commit is a snapshot of your files plus a message, an author and a pointer to its parent. Because every commit is kept, you can go back, compare, or undo. A **branch** is just a movable label that points at a commit, so creating one is nearly free. A **remote** (such as GitHub) is another copy of the repository that you push to and pull from.

The workflow professionals use is simple: `main` always works; every change happens on a short-lived branch; you open a **pull request** (PR), someone (or an automated check) reviews it, and only then does it merge into `main`.

## Deep dive

**The three places a change lives.** Edits start in your *working directory*. `git add` copies them to the *staging area* (the next commit's contents). `git commit` stores the staged snapshot in the repository. Understanding these three places explains most beginner confusion: "I changed the file but it is not in the commit" means you did not stage it.

**Small, named commits.** A commit should do one thing and say what and why: `fix(parser): handle empty input`. The Conventional Commits style used in this course's exercises (`type(scope): description`) makes history readable and lets tools build changelogs. Avoid `update stuff` and avoid giant commits that mix a refactor with a feature, because reviewers cannot tell what changed and `git revert` cannot undo only one of them.

**Branches and merging.** `git switch -c feat/login-retry` creates and moves to a branch. When your branch is merged, Git joins two histories. If both sides changed the same lines you get a **merge conflict**: Git marks both versions in the file and asks you to choose. Conflicts are normal, not a failure. The skill is to keep branches short so conflicts stay small, and to pull from `main` often.

**Undoing things safely.** `git restore <file>` discards uncommitted edits to a file. `git revert <commit>` creates a new commit that undoes an old one, which is safe on shared branches. `git reset --hard` rewrites your working state and can destroy uncommitted work, so treat it as a last resort. Never rewrite history that others have already pulled.

**.gitignore.** Some files must never be tracked: virtual environments, caches, large datasets, and above all files containing secrets (`.env`). Once a secret is committed it lives in history even if you delete the file later, so the fix is to rotate the key, not just remove the line.

**Pull requests.** A PR is a conversation about a change. Write a short description: what, why, how you tested. Keep PRs small enough to review in ten minutes. Reviewers should be able to read the diff, run the tests, and approve.

## Technical example

```bash
git switch -c feat/token-bucket        # new branch for one piece of work
# ...edit files...
git status                              # what changed?
git add rate_limit.py tests/test_rate_limit.py
git commit -m "feat(api): add token bucket rate limiter"
git push -u origin feat/token-bucket    # publish the branch
# open a pull request on GitHub, get CI green, merge
git switch main && git pull             # bring the merged result back
```

## Real-life scenario

Two developers at a small fintech both edit `pricing.py` on Friday afternoon. Developer A commits straight to `main` with the message "stuff" and a half-finished change; the nightly job picks it up and wrong prices go out. With branches and required reviews, A's half-finished work lives on `feat/discounts`, the nightly job only ever sees `main`, and the reviewer notices the missing edge case before merging.

*What if a teammate commits an API key?* Deleting the file in the next commit does not remove it from history, and public repositories are scanned by bots within minutes. The correct response is to revoke and rotate the key immediately, then remove it from the code and add the file to `.gitignore`.

## Common mistakes

- Working on `main` directly.
- Committing generated files, data dumps or `.env`.
- One commit per day instead of one per idea.
- Using `git push --force` on a shared branch.

## Check yourself

1. Which three places can a change be in before it is permanent in the repository?
2. Why is `git revert` safer than `git reset --hard` on a shared branch?
3. A secret was committed three commits ago. List the steps in the right order.
4. What makes a pull request easy to review?
