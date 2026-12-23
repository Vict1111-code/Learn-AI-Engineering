# E07. Follow one page load

**Scenario.** Staff say the appointment website is "not safe". You recorded one visit with `curl -v` and saved it as `pageload.txt`. Lines that start with `>` were sent. Lines that start with `<` came back.

**Task.** Write a file called `summary.txt` with exactly these four lines, filled in from the recording:

```text
address: 203.0.113.80
tls: TLSv1.3
status: 200
cookies: 1
```

`cookies` is the number of `Set-Cookie` lines that came back.

**Hints.**
- `$(...)` puts the output of a command inside a line of text: `echo "status: $(grep ... )"`.
- The address is on the line that contains `IPv4:`.
- `grep -oE 'TLSv[0-9.]+'` prints only the TLS version.
- The status is the third column of the line that starts with `< HTTP`.

**What if** the TLS line is missing from the recording? Then nothing was encrypted, and everyone on that network could read the page and steal the cookie. Your summary would say `tls:` with nothing after it, and that empty space is the finding.

**This is a piece of the project.** You explain these same four steps, in plain words, to a manager who has never heard of DNS.
