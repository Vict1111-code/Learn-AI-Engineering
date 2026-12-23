# Proof: Guessed password

This was the highest open threat that I could repair alone. The test tries eight wrong passwords for one account, one after the other.

Before:

```text
answers: [401, 401, 401, 401, 401, 401, 401, 401]
1 failed
```

After the change (commit https://github.com/example/ward-notes/commit/0000000):

```text
answers: [401, 401, 401, 401, 401, 429, 429, 429]
1 passed
```

After five wrong attempts for a name, the site refuses this name for five minutes, also with the right password.

**What it does not protect.** Somebody who tries one password for a hundred names is not stopped. And anybody can lock out Ngozi for five minutes by typing nonsense for her. For a clinic with 14 people, I think this is acceptable. A second limit for each address would help against the first.
