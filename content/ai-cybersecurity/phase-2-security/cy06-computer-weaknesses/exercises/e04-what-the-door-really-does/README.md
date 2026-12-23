# E04. What the door really does

**Scenario.** The nephew shows you the settings of the SSH door. He points at the last line: `PasswordAuthentication no`. "You see? Only keys." You read the file from the top. Your eyes stop at line 3.

**The file.** One setting per line: a keyword, a space, a value. You get all files as *one* text, already in the order in which the program reads them.

```text
# from sshd_config.d/50-cloud-init.conf
PasswordAuthentication yes
# from sshd_config
Port 22
PermitRootLogin no
PasswordAuthentication no
Match User backup
    PasswordAuthentication yes
    X11Forwarding no
```

- For each keyword, **the first value wins**.
- Large and small letters are the same in a *keyword* (`permitrootlogin`), but not in a value.
- Everything after ` #`, and lines that begin with `#`, are comments.
- `Match ...` begins a block. Its settings are only for the visitors that fit, and there they win over the settings above. It ends at the next `Match`, or at the end of the text. `Match all` fits everybody: what follows is for everybody again.

**Task.**

1. `read(text)` returns two things: a dictionary with the settings for everybody (keywords in small letters), and a list of `(condition, keyword, value)` for the settings in `Match` blocks, in the order of the text. If a condition sets the same keyword twice, only the first one is in the list.
2. `differences(text, wanted, defaults)` returns the sorted list of `(who, keyword, value)` that are not as we want them.
   - `wanted` and `defaults` are dictionaries, for example `{"passwordauthentication": "no"}`. If the text says nothing about a wanted keyword, its value is the one in `defaults`.
   - `who` is `"everybody"`, or the condition of the block, such as `"User backup"`.
   - Settings that are not in `wanted` are not our business.

For the text above, and `wanted = {"passwordauthentication": "no", "permitrootlogin": "no"}`:

```text
[("User backup", "passwordauthentication", "yes"), ("everybody", "passwordauthentication", "yes")]
```

**Hints.** `line.split(None, 1)` cuts at the first white space, and only there. `settings.setdefault(keyword, value)` keeps the first one. For the comments: `line.split(" #")[0]`, after you have looked at the first sign. A variable `condition = None` tells you whether you are in a block.

**What if** the setting is missing completely? Then the *default* of the program counts, and it is `yes` for passwords. "There is nothing about it in the file" is not good news.

**The professional way** on a real server is to ask the program: `sudo sshd -T`, and for one visitor `sudo sshd -T -C user=backup`. You write this exercise because an audit often gets only the files.

**This is a piece of the project.** It is the rule `ssh-setting`.
