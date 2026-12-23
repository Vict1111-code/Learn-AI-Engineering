---
id: c06
title: Keys in the real world
minutes: 60
---

## Concept

The mathematics of the last five lessons is very strong. The people, the laptops and the offices around it are not. The security company Hacken counted the thefts in crypto in the second quarter of 2026. **88 of every 100 stolen dollars** were lost through keys, access and infrastructure. Mistakes in the contracts took far less money. Nobody broke the curve. Somebody opened an email.

So a good engineer asks five questions about every key:

1. **Where** is it?
2. **Who** can use it?
3. **What** is the most that it can do?
4. **How** do we replace it?
5. How would we **know** that it was stolen?

If one of the answers is "hm", you have found your next task.

## Deep dive

| Question | A small project | A larger organisation |
| --- | --- | --- |
| Where? | a file for one user, on an encrypted disk, and a second copy in another building | a device or a service that signs, and never gives the key out |
| Who? | one person with a name, and one substitute | five people, and any three of them must agree |
| What? | one job, such as signing certificates | limits for amount, time and purpose |
| Replace? | one page, and you have practised it | regular changes, and a delay before large actions |
| Know? | a list of every signature | an alarm for everything unusual |

**A permission is not a safe.** The mode `0600` means that other *users of the same computer* cannot read the file. It does nothing when the computer is carried out of the window. For this, you need an encrypted disk. (On Windows this is called BitLocker, on a Mac FileVault, on Linux LUKS.)

**GitHub never forgets.** If you commit a key and delete it one minute later, it is still in the history, and programs look through new commits all day. There is only one repair: treat the key as stolen. So `.gitignore` comes *before* the first key.

**Replacing a key.** Here most plans break. Think of a school that changes the stamp for its certificates. The old papers must stay valid, and new papers with the old stamp must not. So the academy publishes a list of **all** its public keys, each with a first day, a last day, and a state:

- `active`: in use,
- `ended`: retired in peace. What it signed in its time stays good,
- `stolen`: now it becomes interesting.

**The date is a lie.** Your first idea will be: "A stolen key is good for all certificates before the day of the theft." But who writes the date into the certificate? The signer. And now the signer is the thief. He writes *last March*, and smiles. **A date inside a signed text proves nothing.**

You need a witness from outside: a record that was already public before the theft, and that the thief cannot change. The academy publishes the fingerprint of every certificate on the day when it is made. After a theft, a signature of the stolen key counts only if the fingerprint is in this list.

And who watches over the list? If the academy can quietly change it, a dishonest clerk can add a line. This is one of the first *honest* reasons for a blockchain: a public list where everybody can add, and nobody can quietly change. Notice how small it is. Not the PDF. Not the name. One fingerprint and a time.

## Technical example

First the lie about the date, and then the witness:

```python
stolen_on = "2025-06-17"
public_list = {"BSA-2025-0031": "fingerprint of Terna's paper"}      # published in March

papers = [
    {"id": "BSA-2025-0031", "date": "2025-03-14", "print": "fingerprint of Terna's paper", "who": "Terna, honest"},
    {"id": "BSA-2025-0077", "date": "2025-03-20", "print": "fingerprint of a new paper", "who": "customer of the thief"},
    {"id": "BSA-2025-0031", "date": "2025-03-14", "print": "fingerprint of a new paper", "who": "a smarter customer"},
]

for paper in papers:
    by_date = paper["date"] < stolen_on
    by_id = paper["id"] in public_list
    by_print = public_list.get(paper["id"]) == paper["print"]
    print(f"{paper['who']:22} date: {by_date!s:6} ID: {by_id!s:6} fingerprint: {by_print}")
```

It prints:

```text
Terna, honest          date: True   ID: True   fingerprint: True
customer of the thief  date: True   ID: False  fingerprint: False
a smarter customer     date: True   ID: True   fingerprint: False
```

Only the last column tells the truth.

Now a key file that is made for one user, and is never overwritten:

```python
import os
import secrets
import stat

handle = os.open("academy.key", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(handle, "w") as f:
    f.write(secrets.token_bytes(32).hex() + "\n")
print(stat.filemode(os.stat("academy.key").st_mode))

try:                                               # three months later, "only to check something"
    os.open("academy.key", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
except FileExistsError:
    print("there is already a key. I do not touch it.")
os.remove("academy.key")
```

It prints:

```text
-rw-------
there is already a key. I do not touch it.
```

`rw-------` means that the owner can read and write, and the others can do nothing. `O_EXCL` is the most valuable word here: without it, a second start destroys the only key of the academy. The same in Go:

```go
package main

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
)

func create(path string) error {
	f, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o600)
	if errors.Is(err, os.ErrExist) {
		return errors.New("there is already a key. I do not touch it")
	} else if err != nil {
		return err
	}
	return f.Close() // in the project: write the key first, and look at both errors
}

func main() {
	folder, _ := os.MkdirTemp("", "lesson")
	defer os.RemoveAll(folder)
	path := filepath.Join(folder, "academy.key")
	fmt.Println(create(path))
	fmt.Println(create(path))
}
```

It prints:

```text
<nil>
there is already a key. I do not touch it
```

## Real-life scenario

The administrator of an academy leaves. It is not a friendly goodbye. There is shouting, and a plant is thrown. The signing key was on *her own* laptop, because this was practical. She says that she has deleted it. Has she?

*What if* the academy does nothing? Then for years, somebody may be able to make perfect certificates. Perhaps she never does. Perhaps her brother opens a small business.

*What if* it cancels the key, and everything that the key has ever signed? Then 214 graduates, who have done nothing, get the answer "not valid" at their next job. They will also throw plants.

A prepared academy does this, and it takes one hour:

1. The key gets the state `stolen`, with the day of today. The new list goes to the website.
2. A new key is made, in the office, on a device that stays there.
3. The public list of issued fingerprints is checked. Is every honest certificate in it?
4. Employers and graduates get a short, calm message.
5. Somebody looks for certificates that are *not* in the list, because these are the evidence.

*What if* there was never a public list? Then step 3 is impossible, and nobody can help. **You cannot begin to keep a list on the day after the theft.** This is why your project has one from the first day.

*What if* the key had needed two people? Then one angry person could not have done anything. This is not because people are bad. It is because it is unfair to give one person a power that everybody will suspect.

## Common mistakes

- A key in a repository, "only for a minute".
- One single copy. Or a second copy that nobody has ever tested.
- The same key for signing, for paying and for administration.
- Keys in log files, in error messages and in screenshots.
- A plan that says "in case of theft, react immediately". What does the person *do*, at 8:10 on a Tuesday, with a shaking hand?
- Believing the date inside the thing that you are checking.

## Check yourself

1. Your checker sees a right signature from a key that *ended* last month. What must it look at before it answers? And what if the key was *stolen*?
2. Why can "three of five people must agree" be safer than one careful person? And when does it fail?
3. Why is the mode `0600` not enough for a laptop?
4. The academy wants to put the whole PDF on a public blockchain, "for transparency". Give two reasons against it, and a better idea.
5. Write the five questions for a key or a password that you have today, and answer them honestly. Nobody else will see it.

## Sources

Composed from the OWASP *Key Management Cheat Sheet*, Hacken's security report for the second quarter of 2026, the W3C *Verifiable Credentials Data Model 2.0* (state and time of a credential), *Mastering Ethereum*, and the documentation of `os` in Python and in Go.
