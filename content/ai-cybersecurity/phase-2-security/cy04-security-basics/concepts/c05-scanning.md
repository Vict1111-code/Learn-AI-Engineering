---
id: c05
title: Scanning with Nmap
minutes: 60
---

## Concept

A port scan knocks on many doors and writes down which ones answer. You wrote a small scanner in Module 3. **Nmap** is the one that professionals use. It is free, more than 25 years old, and it appears in films, usually used wrongly.

Scanning answers a simple question that surprisingly few owners can answer: **what is open on my computers, and should it be?**

You cannot protect what you do not know. The printer with a web page, the test server from last year, the camera that somebody connected at the weekend: an attacker finds them in an afternoon. It is better if you are first.

**The rule, before the first command.** Scan only what is yours, or what you may scan *in writing*. A scan harms very little, but it looks exactly like the beginning of an attack, because it is one. The Nmap project itself advises written permission. This lesson uses `127.0.0.1`, your own computer, and nothing else. There is one public exception: the Nmap project runs a computer, `scanme.nmap.org`, that you may scan with Nmap a few times a day. Only scanning. No attacks.

## Deep dive

**The first scan.** In your real terminal, with your notes site running on port 5000 and `python3 -m http.server 8000` in a second one:

```text
sudo apt update && sudo apt install -y nmap
nmap -sT -p 22,5000,8000 127.0.0.1
```

This is a real answer:

```text
Starting Nmap 7.94SVN ( https://nmap.org )
Nmap scan report for localhost (127.0.0.1)
Host is up (0.00021s latency).

PORT     STATE  SERVICE
22/tcp   closed ssh
5000/tcp open   upnp
8000/tcp open   http-alt

Nmap done: 1 IP address (1 host up) scanned in 0.04 seconds
```

`-sT` makes complete, polite connections, like your own scanner. `-p` says which doors. Without `-p`, Nmap takes the 1,000 most common ones. **With `-p-`, it takes all 65,535.** People hide things on high numbers, so use it on your own machine. On `127.0.0.1` it takes about a second.

**Something is wrong here.** Port 5000 is *your notes site*. Why does Nmap say `upnp`?

Because it did not look. Port 5000 is in Nmap's list as "upnp", so that is what it prints. **The SERVICE column is a guess from the number.** Anybody can put any program on any port. An attacker's program on port 443 is listed as `https`.

If you want to know, let Nmap talk to the program. `-sV` means *version detection*:

```text
nmap -sT -sV -p 22,5000,8000 127.0.0.1
```

```text
PORT     STATE  SERVICE  VERSION
22/tcp   closed ssh
5000/tcp open   upnp?
8000/tcp open   http-alt uvicorn
```

(On this machine, a different program, `uvicorn`, was using port 8000. We learned that from the scan. This is what scans are for.)

Now there is a **question mark** after `upnp`. It means: "I tried, and I do not recognise it. My guess from the number remains a guess." Below the table, Nmap printed what the program had answered, and there was the truth:

```text
Server: Werkzeug/3.1.9 Python/3.13.18
```

Werkzeug is the server inside Flask. *You* could explain the port, and the tool could not. **A scan report without a human is half a report.**

By the way: your site tells every visitor its exact version. That makes an attacker's search shorter. It is not a hole, but it is a gift.

**The three answers**, as in Module 3:

| State | What happened | It means |
| --- | --- | --- |
| `open` | the door was opened | a program is listening |
| `closed` | "no" (RST) | the computer is there, nobody is listening |
| `filtered` | silence, or a refusal from something in between | a firewall is probably in the way. **You do not know** what is behind it |

*Filtered is not closed.* "I could not look" and "I looked, there is nothing" are different sentences. In a report, never mix them.

**From where do you look?** We scanned the same computer twice, once from inside and once through its address on the network:

```text
nmap -sT -p 5000 127.0.0.1        5000/tcp open
nmap -sT -p 5000 192.0.2.2        5000/tcp closed
```

Same computer, same second, two answers. Flask listens on `127.0.0.1`, so only programs on the computer itself can reach it. A scan is always a view *from one place*. Write into every report from where you looked.

**Keep the result as data.** `-oX file.xml` writes XML, made for programs. `-oN file.txt` is for people. Keep both. A scan from last month is what makes today's useful.

**Be gentle.** Nmap is careful, but old printers, medical devices and factory machines have crashed from simple scans. In a hospital, you do not scan "everything, quickly". You ask which devices are fragile, you begin small, `-T2` makes it slower, and you do it when nobody depends on the machine.

**Afterwards, answer four questions for each open port:**

1. Which program is it?
2. Who needs it?
3. From where must it be reachable?
4. Is it up to date?

If nobody can answer number 2, you have found something.

## Technical example

Here is a shortened real XML file, and a program that reads it. Python has a reader for XML built in:

```python
import xml.etree.ElementTree as ET

SCAN = """<nmaprun scanner="nmap" args="nmap -sT -sV -p 22,5000,8000 -oX during.xml 127.0.0.1" start="1798039287">
<host><status state="up"/><address addr="127.0.0.1" addrtype="ipv4"/>
<ports>
<port protocol="tcp" portid="22"><state state="closed" reason="conn-refused"/><service name="ssh" method="table" conf="3"/></port>
<port protocol="tcp" portid="5000"><state state="open" reason="syn-ack"/><service name="upnp" method="table" conf="3"/></port>
<port protocol="tcp" portid="8000"><state state="open" reason="syn-ack"/><service name="http-alt" product="uvicorn" method="probed" conf="10"/></port>
</ports></host></nmaprun>"""

for host in ET.fromstring(SCAN).iter("host"):
    address = host.find("address").get("addr")
    for port in host.iter("port"):
        if port.find("state").get("state") != "open":
            continue
        service = port.find("service")
        sure = service is not None and service.get("method") == "probed"
        name = (service.get("product") or service.get("name")) if service is not None else "unknown"
        print(address, port.get("portid"), name, "" if sure else "(only a guess from the number)")
```

It prints:

```text
127.0.0.1 5000 upnp (only a guess from the number)
127.0.0.1 8000 uvicorn
```

`method="table"` or `method="probed"`: Nmap says honestly how it knows. Most people who read the screen never notice. Your program does.

*What if a port has no `<service>` at all?* It happens. `find` then returns `None`, and `None.get(...)` is a crash. For this reason, the program checks.

*What if you compare two scans?* Turn each into a set of `(address, port)`. `today - last_month` is what is new, and `last_month - today` is what has gone. Three lines, and the most useful report in network security.

## Real-life scenario

Every first Monday of the month, a small hotel runs one scan of its own network. It takes five minutes, and the result is compared with the last one. For seven months, the report says: *no change*. "Is it not a waste of time?" asks the owner.

In the eighth month, there is one new line: `192.168.1.77  3389/tcp  new`. Port 3389 is Remote Desktop: somebody can control that computer from a distance.

*Whose is it?* The accountant's. The software company had asked him to "open it for a moment" so that they could repair something. That was three weeks ago. Nobody closed it.

*What if there had been no older scan?* Then 3389 is one line among thirty, and nobody knows whether it was always like that. The seven boring reports made the eighth valuable.

*What if they had scanned only the 1,000 common ports?* 3389 is one of them. But the same repair company sometimes uses port 53389, "for security". Only `-p-` finds that.

*What if the port had been open to the internet and not only inside?* Then three weeks would have been a long time. Attackers scan the whole internet for 3389, all day long. The first attempts to log in usually come within hours.

## Common mistakes

- Scanning before asking.
- Believing the SERVICE column.
- "Filtered" reported as "closed", or as "safe".
- Only one scan, from only one place.
- Only the first 1,000 ports, and a sentence like "no other ports are open".
- A list of ports without a sentence about what each one is for.
- Deleting old results.

## Check yourself

1. What is the difference between `-sT` and `-sV`, and why is the second one slower?
2. Nmap says `443/tcp open https`. What do you know, and what do you only suppose?
3. Why can the same port be open and closed at the same moment?
4. A scan finds `filtered` for all 1,000 ports. Write the sentence for the report.
5. Your friend gives you the Wi-Fi password of his office and says "scan it, they do not mind". What is missing?

## Sources

Composed from the *Nmap Reference Guide* and the book *Nmap Network Scanning* (port states, version detection, output formats, legal issues). The scans were made for this lesson with Nmap 7.94 on one computer that belongs to us, with the reference version of the notes site. `192.0.2.2` is that computer's own address.
