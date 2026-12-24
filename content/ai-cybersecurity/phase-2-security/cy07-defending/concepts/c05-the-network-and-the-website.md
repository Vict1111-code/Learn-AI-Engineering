---
id: c05
title: Watching the network and the website
minutes: 60
---

## Concept

Every attack that is controlled from outside must talk to the outside. Every attack on a website must arrive as a
request. So two places see almost every attack, whatever happens on the computers: the **network** and the **web
server's log**.

**Suricata** is a free network sensor used by companies, governments and internet providers. It reads the traffic,
understands protocols like HTTP, DNS and TLS, and compares it with rules. Its rule language comes from Snort, and is
the most widely shared language for network detection. A Suricata rule is one line:

```text
alert http any any -> any any (msg:"Path traversal in a request"; http.uri; content:"../"; sid:1000001; rev:1;)
```

Read it from the left: *what to do* (`alert`), *which protocol* (`http`), *from where to where* (`any any -> any any`),
and in brackets the options: a message for people, a **sticky buffer** that says which part of the request to look in
(`http.uri`), the `content` that must be there, and a unique number (`sid`) with its revision.

Sticky buffers are what make modern rules precise. `http.uri`, `http.host` and `http.user_agent` look only in that
part of an HTTP request. `dns.query` looks only at the name asked in DNS. `tls.sni` looks at the name of the website
that an encrypted connection is made to, which is visible even though the content is not.

## Deep dive

**What the website's log shows.** In Module 5 you repaired the causes of the common website weaknesses. A defender
also watches for the *attempts*, because attempts tell you who is looking, and what they look for. Each weakness has
its fingerprint in the access log:

| Weakness | What the attempt looks like | The real repair (Module 5) |
| --- | --- | --- |
| Path traversal | `../`, often encoded as `..%2f` or `..%5c`, in a file name | only names from a list, never a path from outside |
| SQL injection | quotation marks with pieces of SQL, `' OR '1'='1`, `UNION SELECT` | placeholders, two channels |
| Secret files | `/.env`, `/.git/config`, `/backup.zip` | nothing secret inside the web folder |
| Guessing logins | many `POST /login` from one address | limits, second factor |

Attempts arrive **encoded**. A browser writes a space as `+` or `%20`, a quotation mark as `%27`, and a slash as `%2F`.
A rule that looks only for `../` misses `..%2f`. Python shows what the server will understand:

```python
from urllib.parse import unquote_plus

for query in ["file=leaflet-417.pdf", "file=..%2F..%2Fetc%2Fpasswd", "q=%27+OR+%271%27%3D%271", "q=credit+union+card"]:
    print(f"{query:30} -> {unquote_plus(query)}")
```

It prints:

```text
file=leaflet-417.pdf           -> file=leaflet-417.pdf
file=..%2F..%2Fetc%2Fpasswd    -> file=../../etc/passwd
q=%27+OR+%271%27%3D%271        -> q=' OR '1'='1
q=credit+union+card            -> q=credit union card
```

The last line is a customer who wants a credit union card. A rule for the word `union` alone would call her an
attacker. Look for the pieces that only make sense *together*: `union+select`, a quotation mark followed by `or`.

**An alert for an attempt is not an incident.** The internet probes every website, every day. An attempt that got a
`400` or `404` answer failed. What matters is: did any request from that address get a `200` where it should not have,
and does the same address appear in other logs? In the lab, it does: the address that probed the shop at 21:42 is the
one that guessed a password at 22:41.

**Calls home.** A program that an attacker controls asks for orders again and again. This is a *beacon*. The content is
encrypted, but three things are visible: the name it asks DNS for, the name in TLS, and the **rhythm**. People browse
in bursts. Programs call on a timer. The *coefficient of variation*, the standard deviation of the gaps divided by
their mean, measures how regular the gaps are:

```python
import statistics

beacon = [45.3, 44.1, 46.0, 45.2, 44.8, 45.9, 44.4]                    # seconds between calls, all night
person = [3.0, 1.2, 640.0, 12.5, 2.1, 1500.0, 30.2]                    # Kemi reading the news

for name, gaps in (("beacon", beacon), ("person", person)):
    print(name, round(statistics.pstdev(gaps) / statistics.mean(gaps), 3))
```

It prints:

```text
beacon 0.015
person 1.699
```

Below about 0.1 is a clock. Our own backup is a clock too, so a hunt for beacons must know which destinations are ours.
Attackers know about this, and add random gaps (*jitter*) of 20 to 50 percent. Then rhythm alone is not enough, and you
add other questions: a name that nobody else calls, a server that should talk to almost nobody, calls at 3 a.m.

## Technical example

Indicator rules and behaviour rules, side by side, for Suricata:

```text
# behaviour: holds on any night
alert http any any -> any any (msg:"Encoded path traversal"; http.uri; content:"..%2f"; nocase; sid:1000002; rev:1;)
# indicator: holds for this incident only
alert dns any any -> any any (msg:"Beacon domain of incident 2027-02-12"; dns.query; content:"cdn-upd4te.test"; nocase; sid:1000101; rev:1;)
```

The indicator rule is still worth writing. For a week, it answers "did any *other* computer call the same name?", and
you can share it with partners. But it expires, and you write it knowing that.

`nocase` belongs to the `content` before it. Names in DNS have no capital letters by rule, but attackers like to mix
them (`CDN-Upd4te.TEST`), and so does some software.

## Real-life scenario

At 21:42, seven requests reach Kola's shop from one address: three path traversals, two SQL probes, `/.env` and
`/.git/config`. All are refused, because the shop was repaired last year. Emeka sees them the next day and shrugs:
"The internet is always like this."

*What if he had compared the address with the login log?* He would have found it again at 22:41, logging in as
`tunde` on jump-01. A refused probe is not an incident. The same address, one hour later, inside, is.

*What if the till server could only reach the payment provider and Kola's own servers?* Its calls to
`cdn-upd4te.test` would have been refused by the firewall, and the loader would have waited for orders that never came.
An allow-list for outgoing traffic on servers is one of the strongest and least loved defences.

*What if the shop had not been repaired?* The attempt with `../` would have answered `200` with a file from the server.
The log would show it, but only *after*. Detection tells you that something happened. Only the repair prevents it.

## Common mistakes

- Rules that look only for the plain text, and not for its encoded forms.
- Rules for single words like `union`, `select` or `script`. Shops sell union cards and scripted greeting cards.
- Treating every probe as an incident, and so treating none as one.
- Looking for beacons without excluding your own backup and monitoring.
- Thinking that encryption hides everything. The names and the rhythm are still visible.
- Forgetting that `nocase` belongs to the `content` before it.

## Check yourself

1. What does the sticky buffer `http.uri` do, and why is it better than looking in the whole packet?
2. Write the encoded form of `../` that a browser may send.
3. A request with `UNION SELECT` got the answer `500`. Is that good or bad news? What do you look at next?
4. Why does a beacon still show its rhythm when its content is encrypted?
5. When is an indicator rule worth writing, and when does it stop being useful?

## Sources

Composed from the Suricata user guide (rules, sticky buffers, HTTP, DNS and TLS keywords), the OWASP Web Security
Testing Guide on path traversal, MITRE ATT&CK T1071 (Application Layer Protocol) and T1190 (Exploit Public-Facing
Application), and published research on beacon detection by its regularity.
