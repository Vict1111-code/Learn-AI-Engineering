---
id: c03
title: Programs that trust too much
minutes: 55
---

## Concept

In lesson 2, we said: "This program has a hole." But what *is* a hole? How can a text or a picture that somebody sends take over a computer?

You already know half of the answer. In Module 5, a text became a command, because data and instructions used the same channel. There is a second family of holes, and it is older. It appears in programs written in languages such as C and C++, and most of the important programs of the world are written in them: Windows, Linux, browsers, the software in your router.

These languages are extremely fast, because they do exactly what you say and check nothing. If you say "put these 20 letters into this box for 8", they do it. The other 12 letters land in the *next* box. Nobody complains. And in the next box, there may be something important.

You do not have to write such an attack to understand it, and you will not write one here. You have to know three things: **why it happens, how a system is built so that it is not a catastrophe, and what you, as the person who runs the computer, can do about it.**

## Deep dive

**Memory is one long row of boxes.** Let us build a small one in Python. The first 8 boxes are for a name, and the next 8 for the role:

```python
memory = bytearray(16)

def write(start, text):                       # like C: it checks nothing
    for i, byte in enumerate(text.encode()):
        memory[start + i] = byte

def read(start, length):
    return memory[start:start + length].rstrip(b"\0").decode()

write(8, "nurse")
write(0, "ada")
print("name:", read(0, 8), "| role:", read(8, 8))

write(0, "ada-the-great")                     # 13 letters for 8 boxes
print("name:", read(0, 8), "| role:", read(8, 8))
```

It prints:

```text
name: ada | role: nurse
name: ada-the- | role: great
```

Nobody changed the role. Somebody typed a long *name*. The five letters too many ran over into the next field. This is called a **buffer overflow** ("buffer" is the box). If the next box contains not a role, but the information *where the program continues*, then a long name can decide what the program does next. This is how a text can become an action.

**Reading too much is just as bad.** In 2014, a hole called *Heartbleed* was found in OpenSSL, the program that protects a great part of the web. A visitor could say: "Please repeat my word. It has 500 letters." The word had only 4. The server believed the number, and sent the 4 letters together with the 496 that happened to be next to them in its memory:

```python
memory = b"bird" + b"|password of the next visitor: ...|"

def repeat_trusting(word_length_claimed):
    return memory[:word_length_claimed]

def repeat_careful(word, word_length_claimed):
    if word_length_claimed != len(word):
        return b""                                       # the two do not fit: no answer
    return word

print(repeat_trusting(24))
print(repeat_careful(b"bird", 24), repeat_careful(b"bird", 4))
```

It prints:

```text
b'bird|password of the nex'
b'' b'bird'
```

**The rule behind both:** *never believe a length, a size or a number that somebody sends along with the data. Measure it yourself.* You did this in Module 5, when you did not believe the browser about the type of a file.

**And Python?** Python checks every box. If you write outside, it stops with an error, and nothing is overwritten. Such languages are called **memory-safe**: Python, Java, JavaScript, Go, and Rust, which is made for the same work as C. This is not a small difference. For many years, about 70% of the serious holes in great systems were of this kind. Google began to write new parts of Android in memory-safe languages, and the share fell from 76% in 2019 to 24% in 2024, and below 20% in 2025. Nobody became more careful. The *tool* made the mistake impossible.

So when you choose a program that will be open to the internet, "in which language is it written?" is a fair question.

**Walls inside the computer.** Modern systems know that programs have mistakes. They make it difficult to use them:

- **Data is not a program.** Boxes for data are marked, and the processor refuses to execute them.
- **Random places** (ASLR). At each start, everything is in another place. Whoever wants to jump somewhere does not know where.
- **Small guards.** Between the boxes, there is a random number. If it has changed, something ran over, and the program stops at once. A crash is much better than a visitor.

You get these for free, *if your system is not old and you do not switch them off*. "Turn off this protection, then my program runs" is one of the most expensive tips on the internet.

**What *you* decide: how much can a broken program do?** This is the part for the person who runs the computer, and it is where you can win. Ask three questions about each program:

1. **Does it have to run at all?** A program that is not there has no holes. The best update is `apt remove`.
2. **Who can reach it?** The database speaks only to the web server on the same computer. So it listens on `127.0.0.1`, and not on `0.0.0.0`.
3. **With which rights does it run?** Not as root. As a user of its own, who can read exactly the files that it needs.

On Linux, `systemd` can put a program into a small room with a few lines:

```text
[Service]
User=booking
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
ReadWritePaths=/var/lib/booking
```

In words: it is a normal user, it can never get more rights, the whole system is read-only for it, it does not see the homes of the people, and it may write only in one folder. If somebody takes over this program, he is in an empty room. `systemd-analyze security booking` gives marks for it.

## Technical example

Which programs of this computer can be reached from outside, and who agreed to it? The command `ss -tulnH` prints one line for each open door. The fifth column is the address:

```python
LISTENING = """\
tcp LISTEN 0 4096 0.0.0.0:22 0.0.0.0:*
tcp LISTEN 0 244 127.0.0.1:5432 0.0.0.0:*
tcp LISTEN 0 511 *:443 *:*
tcp LISTEN 0 32 0.0.0.0:21 0.0.0.0:*
tcp LISTEN 0 4096 [::1]:631 [::]:*
"""
AGREED = {"22/tcp", "443/tcp"}

for line in LISTENING.splitlines():
    kind, _, _, _, local, *_ = line.split()
    address, port = local.rsplit(":", 1)
    inside = address.strip("[]").split("%")[0] in ("::1",) or address.startswith("127.")
    door = f"{port}/{kind}"
    print(f"{door:<9} {'only this computer' if inside else 'agreed' if door in AGREED else 'OPEN, and nobody agreed to it'}")
```

It prints:

```text
22/tcp    agreed
5432/tcp  only this computer
443/tcp   agreed
21/tcp    OPEN, and nobody agreed to it
631/tcp   only this computer
```

Port 21 is a very old way to exchange files (FTP). Nobody uses it. Nobody switched it off. It is not a hole, it is a *possibility* for one, and it costs nothing to remove it.

*What if you only close it in the firewall?* That is good as a second wall. But the program is still running, and the next change to the firewall opens it again. Remove first, then close.

*What if somebody does need it?* Then he will call you. That is allowed. Better one phone call than one open door for four years.

## Real-life scenario

A small hotel has a computer in the cellar. It controls the heating, and eight years ago a technician installed on it a program for remote control, "so that I do not have to drive here each time". The technician has retired.

*What does the owner see?* The heating works.

*What does a scanner on the internet see?* A door, with the name of the program and its version from eight years ago. For this version, there are four published holes.

*What if somebody comes in?* The program runs as administrator, because this was easier. The computer is in the same network as the one at the reception, with the names and passports of the guests.

*Which of the three questions helps?* The first: does it have to run? No, since the technician retired. Two minutes of work.

*What if it is needed?* Second question: who can reach it? Only through a VPN, with a second factor, and only when somebody opens it. Third: with which rights? With those for the heating.

*And the hole itself?* Nobody in this story ever had to understand it. That is the good news. You protect yourself against mistakes that you do not know, by deciding how much a mistake can cost.

## Common mistakes

- "Our program has no holes." Every large program has some. Nobody knows them yet.
- Everything runs as root, "because then it works".
- A test server on `0.0.0.0`, "only for this afternoon".
- Believing a length or a size in the data.
- Switching off a protection of the system, because a page on the internet says so.
- Closing a door only in the firewall, and leaving the program running.

## Check yourself

1. Explain a buffer overflow with a form on paper where somebody writes over the edge of a field.
2. Why is a crash often the better result?
3. What does a memory-safe language do that C does not?
4. A database listens on `0.0.0.0:5432`. Name two things that you change.
5. You cannot repair the hole, because nobody knows it yet. What can you still do?

## Sources

Composed from the Google Security Blog (memory safety in Android, 2022 to 2025), the public description of Heartbleed (CVE-2014-0160), and the manual pages of `ss` and `systemd.exec`. The hotel is invented.
