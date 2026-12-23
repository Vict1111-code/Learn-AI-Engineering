# E05. What can a listener see?

**Scenario.** You recorded your own page load, as in lesson 4, and exported it. Now you want two things: the story of the connection in simple words, and a list of secrets that travelled on a postcard.

**The packets** are a list of dictionaries, like this:

```text
{"protocol": "TCP",     "info": "54872 → 5000 [SYN]",        "body": ""}
{"protocol": "TLSv1.3", "info": "Client Hello (SNI=x.example)", "body": ""}
{"protocol": "HTTP",    "info": "POST /login HTTP/1.1",       "body": "6e616d653d6164612670..."}
```

`body` is the content of a form in hexadecimal, as `tshark` prints it.

**Task 1.** `stages(packets)` returns the stages in the order in which they happened. The same stage several times *in a row* appears only once.

| Packet | Stage |
| --- | --- |
| protocol `DNS` | `"name lookup"` |
| protocol `TCP`, and the info contains `[SYN` | `"greeting"` |
| protocol `TCP`, and the info contains `[FIN` or `[RST` | `"goodbye"` |
| protocol begins with `TLS`, and the info contains `Hello` | `"agree on a secret"` |
| protocol begins with `TLS`, everything else | `"secret talk"` |
| protocol `HTTP`, and the info begins with `HTTP/` | `"answer"` |
| protocol `HTTP`, everything else | `"request"` |
| everything else, such as a simple `[ACK]` | no stage: ignore it |

**Task 2.** `exposed(packets)` returns a list of tuples `(info, field)` for each form field in an HTTP packet whose name contains `pass`, `pin`, `token` or `secret`, with capital or small letters, and whose value is not empty. In the order in which they appear.

**Never return the value itself.** You are writing a report, and reports are read by many people.

**Hints.** `bytes.fromhex(body).decode(errors="replace")`, then `parse_qs(text)` from `urllib.parse`. It leaves out empty values by itself. A body can be damaged: `fromhex` then raises a `ValueError`. Ignore this packet, and continue. For "in a row only once", look at the last element of your list: `if not result or result[-1] != stage`.

**What if** you put the password into the report "as proof"? Then the report itself is now the leak, and it will stay in eleven mailboxes.

**This is a piece of the project.** There, you record your own site and explain what a listener learns.
