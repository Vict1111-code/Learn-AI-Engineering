---
id: c05
title: Networks
minutes: 50
---

## Concept

A network is computers sending each other small messages called **packets**. To deliver one, you need two things: an **address** and a **door**.

- The **IP address** finds the computer, as a street address finds a building. Example: `192.168.1.20`.
- The **port** finds the right program on it, as a flat number finds the right door. Example: port `443` for secure websites.

`192.168.1.20:443` means "door 443 at that building".

A program that waits for visitors is **listening** on a port. If nobody is listening, the door is closed and nothing can come in that way. So one of the first questions in security is: *which doors on this computer are open, and should they be?*

## Deep dive

**Two kinds of address.** Your phone at home probably has an address like `192.168.1.7`. So does somebody's phone in another country. That works because three ranges are reserved for **private** networks and never used on the public internet:

| Private range | Often seen in |
| --- | --- |
| `10.0.0.0` to `10.255.255.255` | companies, schools |
| `172.16.0.0` to `172.31.255.255` | servers, Docker |
| `192.168.0.0` to `192.168.255.255` | homes, small offices |

Your **router** has one public address and shares it. When your phone asks for a page, the router writes its own address on the packet, remembers who asked, and passes the answer back. This is called **NAT**. A side effect is that strangers cannot start a conversation with your phone, because the router would not know which device they mean. That is helpful, but it is not a complete defense: it does nothing about someone who is already on your Wi-Fi.

One special address is `127.0.0.1`, also called **localhost**. It always means "this same computer".

**Ports come in three ranges**, managed by a body called IANA:

| Range | Use |
| --- | --- |
| 0 to 1023 | well-known services |
| 1024 to 49151 | registered for particular programs |
| 49152 to 65535 | temporary, picked for one conversation |

Learn these: **22** SSH (remote control of Linux), **53** DNS, **80** HTTP, **443** HTTPS, **445** Windows file sharing, **3306** MySQL database, **3389** Windows remote desktop, **5432** PostgreSQL database. IANA itself warns that a port number proves nothing: any program can listen on any port. Treat the number as a clue.

**TCP and UDP.** Packets get lost. **TCP** numbers them, confirms them and sends lost ones again. It opens with a **three-way handshake**: "can we talk?" (SYN), "yes, can you hear me?" (SYN-ACK), "yes" (ACK). Web pages, email and SSH use it. **UDP** just sends, with no handshake. It suits live calls and DNS questions, where a late answer is useless anyway. The handshake matters to you: a port scanner decides that a port is open because something answered with SYN-ACK.

**Where a program listens matters as much as the port.**

- Listening on `127.0.0.1:3306`: only programs on the same computer can connect.
- Listening on `0.0.0.0:3306`: *every* network the computer is on can connect.

The same database, with one setting different, is either private or open to the building. Many large data leaks began exactly there.

**Finding your way.** `ping host` asks "are you there?". `traceroute host` lists the routers on the way. `ip addr` shows your addresses (on Windows, `ipconfig`). `ss -tln` lists the TCP ports your computer is listening on.

## Technical example

This is saved output from `ss -tln` on a clinic's computer. The column that matters is the fourth: the address and port it listens on.

```bash
cat > ports.txt <<'P'
State  Recv-Q Send-Q Local Address:Port Peer Address:Port
LISTEN 0      128    0.0.0.0:22         0.0.0.0:*
LISTEN 0      511    0.0.0.0:80         0.0.0.0:*
LISTEN 0      70     127.0.0.1:5432     0.0.0.0:*
LISTEN 0      151    0.0.0.0:3306       0.0.0.0:*
P
grep LISTEN ports.txt | tr -s ' ' | cut -d' ' -f4 | grep '^0.0.0.0' | cut -d: -f2
```

It prints:

```text
22
80
3306
```

Step by step: keep the LISTEN lines, squeeze repeated spaces into one, take column 4, keep those open to every network, take the part after the colon.

Now read it. Port 22 is remote control: acceptable if passwords are strong and only certain people need it. Port 80 is a website: expected. Port 3306 is a **database open to every network**. The other database, on 5432, listens only on `127.0.0.1`, which is the safe way. Somebody should fix 3306 today.

Why does the second `grep` begin with `^`? The last column also contains `0.0.0.0`. After `cut` it is gone here, but the habit of saying "at the start" prevents quiet mistakes.

## Real-life scenario

A guest house offers free Wi-Fi. The booking computer at reception is on the *same* network as the guests, and it shares a folder of passport scans on port 445 so that the manager can open them from his office. There is no password on the share, because "it is only inside the building".

A bored guest runs a scanner, sees port 445 open, and opens the folder. No special skill was needed. He is inside the building, and so is every other guest.

*What if reception and guests had separate networks?* The guest's scan would find nothing. Many cheap routers can already do this: it is the "guest network" switch.

*What if the share had a strong password but stayed open?* Better, but the door is still there to be tried every night. The best door is one that is not there: turn off what you do not need, then protect what remains.

*What if the manager says "we have a firewall, so we are fine"?* Ask where it stands. A firewall at the internet connection does not see traffic between a guest's laptop and the reception computer. Both are already inside.

**One rule before you try any of this.** Scan only your own computer, or systems whose owner has given you written permission. Scanning a stranger's network is a crime in many countries, even if you change nothing.

## Common mistakes

- Thinking every open port is a hole. It is a question: what is this, and who needs it?
- Forgetting the difference between `127.0.0.1` and `0.0.0.0`.
- Trusting the port number. A web server can run on port 22.
- Believing that "inside the network" means "safe".
- Scanning first and asking for permission later.

## Check yourself

1. Explain IP address and port to a friend using a building.
2. Your phone and a stranger's phone abroad both have `192.168.1.7`. Why is that not a problem?
3. Why is a database on `127.0.0.1:3306` safer than one on `0.0.0.0:3306`?
4. What are the three messages of the TCP handshake, and what does a scanner learn from the second?
5. In the guest house, which single change would have helped most? Defend your choice.

## Sources

Composed from the IANA port number registry and RFC 6335 (port ranges), RFC 1918 (private addresses), RFC 9293 (TCP), and Cisco Networking Academy's *Networking Basics*.
