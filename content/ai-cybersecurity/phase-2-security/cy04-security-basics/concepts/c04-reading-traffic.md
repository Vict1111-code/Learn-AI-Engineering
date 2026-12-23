---
id: c04
title: Reading traffic
minutes: 60
---

## Concept

Everything that a computer sends over a network is cut into **packets**. A packet is like a postcard: on it are the sender, the receiver, and a piece of the message. Everyone who carries it can read it.

A program that shows you these postcards is a **packet analyser**. The most famous is **Wireshark**, with windows and colours. Its sister for the terminal is `tshark`, and the small classic is `tcpdump`. All three are free.

Why learn this?

- **To know, and not to believe.** "The app is encrypted," says the seller. Look.
- **To find faults.** "The website is slow." Is it the name lookup, the connection, or the server?
- **To find intruders.** Every program that sends data home must send packets.

**The rule.** Record only your own traffic, on your own computer or your own network, or with written permission. Other people's traffic contains their lives. In many countries, listening to it is a crime of its own, separate from breaking in.

## Deep dive

**Layers.** Each packet is several envelopes inside each other:

| Envelope | On it | Asks |
| --- | --- | --- |
| Ethernet or Wi-Fi | hardware addresses | which device in this room? |
| IP | `127.0.0.1` to `127.0.0.1` | which computer? |
| TCP or UDP | port 54872 to port 5000 | which program? |
| HTTP, DNS, TLS... | the message | what do you want? |

Wireshark opens all of them for you, one below the other.

**A real recording.** We started the notes site from the last module, recorded, and created an account. This is what `tshark` shows (the right side is shortened):

```text
 1  0.000000  127.0.0.1 → 127.0.0.1  TCP   54872 → 5000 [SYN]
 2  0.000059  127.0.0.1 → 127.0.0.1  TCP   5000 → 54872 [SYN, ACK]
 3  0.000095  127.0.0.1 → 127.0.0.1  TCP   54872 → 5000 [ACK]
 4  0.000146  127.0.0.1 → 127.0.0.1  HTTP  POST /signup HTTP/1.1
 5  0.000150  127.0.0.1 → 127.0.0.1  TCP   5000 → 54872 [ACK]
 6  0.093516  127.0.0.1 → 127.0.0.1  TCP   HTTP/1.1 302 FOUND  [part 1]
 8  0.093568  127.0.0.1 → 127.0.0.1  HTTP  HTTP/1.1 302 FOUND
10  0.093747  127.0.0.1 → 127.0.0.1  TCP   54872 → 5000 [FIN, ACK]
11  0.093871  127.0.0.1 → 127.0.0.1  TCP   5000 → 54872 [FIN, ACK]
```

Read it like a conversation:

- **1 to 3** are the greeting, the *three-way handshake*. SYN: "May I?" SYN, ACK: "Yes, may I too?" ACK: "Yes."
- **4** is the request. The door `54872` was chosen by the browser, only for this conversation.
- Between **5** and **6**, almost a tenth of a second passes. Compare it with the other times, which are *thousands of times* smaller. What takes so long? You know it: `scrypt`. You can see your password hashing in the network.
- **10 and 11**: FIN, "goodbye", from both sides.

Two more letters that you will meet: **RST** means "no, and stop talking". You see it when a door is closed.

**And now the bad part.** Packet 4 contains this. `tshark` shows it as numbers. Each pair is one letter:

```python
from urllib.parse import parse_qs

packet_4 = "6e616d653d6e676f7a692670617373776f72643d666f75722b74697265642b676f6174732b73696e67"
text = bytes.fromhex(packet_4).decode()
print(text)
print(parse_qs(text))
```

It prints:

```text
name=ngozi&password=four+tired+goats+sing
{'name': ['ngozi'], 'password': ['four tired goats sing']}
```

The password. Not a hash: *the password*. You did everything right in the database, and it still travelled over the network on a postcard. Your hashing protects it *after* it has arrived.

This recording was made inside one computer, so no stranger could see it. In a café, over `http://`, it would be different.

**The same with HTTPS.** We started the same site with a certificate, and did the same again:

```text
 1  TCP      55680 → 5444 [SYN]
 2  TCP      5444 → 55680 [SYN, ACK]
 3  TCP      55680 → 5444 [ACK]
 4  TLSv1    Client Hello (SNI=notes.example)
 6  TLSv1.3  Server Hello, Change Cipher Spec, Application Data, ...
 8  TLSv1.3  Change Cipher Spec, Application Data
 9  TLSv1.3  Application Data
10  TLSv1.3  Application Data
```

We searched the whole recording for the word `goats`, which is in the password. **Not found.** `Application Data` is all that a listener gets.

But look at packet 4. **`notes.example` is readable.** The browser says the name before the encryption begins, so that the server knows which certificate to show. This is called *SNI*. (A newer technique, *Encrypted Client Hello*, hides it. Not every site and network supports it yet.)

So this is what a listener learns from HTTPS: *who* spoke to *whom*, *when*, *how often* and *how much*. Not *what*. And this is often enough. A person who opens the site of a cancer clinic at night, four times in one week, has told a story without one readable word.

**Filters.** A minute of recording can have 10,000 packets. In Wireshark, type a filter in the bar at the top:

| Filter | Shows |
| --- | --- |
| `http.request` | all requests without encryption |
| `dns` | all name lookups |
| `tcp.port == 5000` | one door |
| `ip.addr == 192.168.1.20` | one computer, in both directions |
| `tcp.flags.syn == 1 && tcp.flags.ack == 0` | every *attempt* to open a connection |

Then right-click on a packet and choose **Follow, TCP Stream**. You see the whole conversation as text.

**Record your own.** In your real terminal, in a codespace or a virtual machine, with your notes site running:

```text
sudo apt update && sudo apt install -y tcpdump tshark
sudo tcpdump -i lo -w mine.pcap 'tcp port 5000'        # now create an account in the browser, then press Ctrl+C
tshark -r mine.pcap
tshark -r mine.pcap -Y http.request -T fields -e http.request.method -e http.request.uri -e http.file_data
```

`lo` is the computer talking to itself. **Treat the file `mine.pcap` like a password**: it contains one. It never goes into Git.

## Technical example

`tshark` can export the fields that you want as CSV, and then you use what you learned in Module 2. Who opened connections to whom?

```python
import csv, io
from collections import Counter

exported = """time,source,destination,port,syn,ack
0.00,192.168.1.20,192.168.1.1,53,0,0
0.03,192.168.1.20,203.0.113.10,443,1,0
0.09,203.0.113.10,192.168.1.20,51200,1,1
0.10,192.168.1.20,203.0.113.10,443,0,1
9.00,192.168.1.35,192.168.1.20,21,1,0
9.01,192.168.1.35,192.168.1.20,22,1,0
9.02,192.168.1.35,192.168.1.20,23,1,0
9.03,192.168.1.35,192.168.1.20,80,1,0
9.04,192.168.1.35,192.168.1.20,445,1,0
"""

doors = {}
for row in csv.DictReader(io.StringIO(exported)):
    if row["syn"] == "1" and row["ack"] == "0":                      # the first knock of a connection
        doors.setdefault((row["source"], row["destination"]), set()).add(int(row["port"]))

for (source, destination), ports in doors.items():
    note = "  <-- why so many different doors?" if len(ports) >= 5 else ""
    print(f"{source} -> {destination}: {sorted(ports)}{note}")
```

It prints:

```text
192.168.1.20 -> 203.0.113.10: [443]
192.168.1.35 -> 192.168.1.20: [21, 22, 23, 80, 445]  <-- why so many different doors?
```

The first computer opened one website. The second knocked on five different doors of a colleague's computer within a twentieth of a second. No human does this. It is a **port scan**, and in the next lesson you will do one yourself. Now you know how it looks from the other side.

*What if the attacker knocks only once an hour?* Then "five within a minute" does not find him, and you need to count over a whole day. For each rule there is a way around it. You saw the same in the log project.

## Real-life scenario

A clinic buys a "secure" baby monitor for the room where newborns sleep. On the box: *bank-level encryption*. Amaka, who is learning security, connects it to a small network of her own and records for ten minutes. She has asked the manager first, and has it in writing.

She sees three things:

1. The video is encrypted. Good.
2. Every 30 seconds, the device sends a small packet to a server in another country. It is not encrypted, and contains the name of the Wi-Fi network, and the clinic's name.
3. When she signs in to the app, her password goes through `http://`.

*What if she had only believed the box?* The video was really encrypted. The advertising did not lie. It only did not say the rest.

*What if she had recorded the clinic's whole network, to be thorough?* Then she would have recorded doctors, patients and private messages, and *she* would have been the incident. She built a small network with one device in it. This is what good testers do.

*What does she recommend?* A different device. And until then: a separate Wi-Fi network for devices, a password that is used nowhere else, and a letter to the manufacturer.

## Common mistakes

- Recording a network that is not yours, "only to look".
- Sharing a recording. It contains passwords, cookies and names. Cut out what you need.
- "It is HTTPS, so nobody knows what I do." They know where you are, and when.
- Reading packet by packet. Filter first.
- "I see no password, so there is none." Perhaps you did not record at the right moment, or in the right place.
- Blaming the network when the server is slow. Look at the times.

## Check yourself

1. Put in order: HTTP request, SYN, DNS answer, Client Hello.
2. In the recording above, how do you see that the server was thinking, and not that the network was slow?
3. What can the owner of a café see when you use HTTPS? What can he not see?
4. Which filter shows only name lookups? What could a list of them tell about a family?
5. You find a colleague's password in a recording that you were allowed to make. What do you do with the recording, and what do you say?

## Sources

Composed from the *Wireshark User's Guide*, the `tshark` and `tcpdump` manual pages, and Chris Greer's Wireshark lessons. The two recordings were made for this lesson, with the reference version of the notes site from Module 3. The table in the technical example is made up.
