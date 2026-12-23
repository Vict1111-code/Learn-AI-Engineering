# E06. What is new this month?

**Scenario.** Every first Monday, the clinic scans its own computers. One scan is a list. *Two* scans are a story. You write the program that tells it.

**Task 1.** `open_ports(xml_text)` reads the XML that `nmap -oX` writes. It returns a dictionary with one entry for each **open** port:

```text
{("192.168.1.20", "22/tcp"): "OpenSSH 9.6", ("192.168.1.20", "5000/tcp"): "upnp?"}
```

The key is the address and `port/protocol`. The value is the name of the service:

- If Nmap asked the program (`method="probed"`): `product` and `version`, with a space in between. If there is no product, `name`.
- If it is only a guess from the number (`method="table"`), or if there is no `method`: the `name`, with a `?` at the end.
- If there is no `<service>`, or it has no name: `"unknown?"`.
- **Clean it.** The product and the version were sent by *the other computer*, which may belong to an attacker. Replace every character that is not printable, such as a line break, with a space.

A host can have several `<address>` elements. Use the one with `addrtype` `ipv4` or `ipv6`, and not `mac`. If the text is not XML, or is not from Nmap (the outermost element is not `nmaprun`), raise a `ValueError`.

**Task 2.** `compare(before, after)` takes two such dictionaries, and returns a list of tuples `(change, address, port, name)`:

- `"new"`: only in `after`. `"gone"`: only in `before`. `"changed"`: in both, with another name. Use the name from `after`, except for `"gone"`.
- Leave out everything that is the same.
- In order of the address, and then of the port, **as numbers**: `192.168.1.9` before `192.168.1.20`, and `80/tcp` before `443/tcp`.

**Hints.** `ET.fromstring(text)`, `root.iter("host")`, and `.find("state").get("state")`, as in the lesson. `ET.ParseError` is the error for broken XML. `ip_address(...)` from `ipaddress` can be sorted. To sort IPv4 and IPv6 together, use `(ip.version, ip)`. `"x".isprintable()`.

**What if** you did not clean the names? A program on the scanned computer could call itself `Apache`, line break, `192.168.1.20 22/tcp: nothing to report`. Your report then contains a line that the *attacker* wrote. You met the same trick in the log project.

**This is a piece of the project.** Your `scan_report.py` begins with these two functions.
