---
id: c01
title: Inside a computer
minutes: 45
---

## Concept

A computer does one thing: it follows instructions, very fast. Four parts matter to you.

- The **processor (CPU)** carries out the instructions.
- **Memory (RAM)** holds what the processor is working on right now. It is fast, and it is emptied when the power goes off.
- **Storage** (an SSD or hard disk) keeps files when the power is off. It is much larger and much slower.
- The **operating system** (Windows, macOS, Linux, Android) shares those parts between programs and decides who may do what.

Think of a tailor. Storage is the cupboard full of cloth. Memory is the cutting table. The processor is the tailor's hands. Nothing can be sewn while it is still in the cupboard: it has to come to the table first. A small table means constant trips to the cupboard, and that is exactly why a laptop with little memory feels slow.

When you double-click a program, the operating system copies its instructions from storage into memory and starts running them. A program that is running is called a **process**.

## Deep dive

**One processor, many programs.** Your laptop may run 200 processes on 4 or 8 processor cores. The operating system gives each process a tiny turn, then switches to the next. The turns are so short that everything appears to run at once. Each process behaves as if it owned the whole machine. The free textbook *Operating Systems: Three Easy Pieces* calls this *virtualization*: the operating system takes one physical thing and presents it as many.

**Every process gets private memory.** A process never sees the real memory addresses. The operating system gives each one its own private view, so your music player cannot read what your banking app has in memory. This is not only tidy, it is one of the most important security walls in a computer. A lot of serious attacks are attempts to get over it.

**What happens when memory is full.** The system moves pieces that are not in use out to storage, a trick called **swapping**. When the program needs that piece again, it must wait for it to be fetched back. Memory answers in roughly 100 nanoseconds. An SSD takes hundreds of times longer, and an old spinning disk takes tens of thousands of times longer. So a computer that swaps all the time is not broken. It is waiting.

**The kernel and everyone else.** The core of the operating system is the **kernel**. It is the only software allowed to touch the hardware directly. Ordinary programs run with fewer rights and must *ask* the kernel to open a file or send something over the network. The kernel checks who is asking before it agrees. Every permission you will study in lesson 4 is enforced at this point.

**User accounts.** Each process runs *as* a user. If you start a program, it can do what you can do, and no more. On Linux one account, **root**, can do everything. On Windows the equivalent is an administrator. This is why "do not work as administrator every day" is real advice: a harmful program you start by accident receives your rights, whatever they are.

**Why security people care about memory.** Data on a disk can be encrypted. To be *used*, it must be decrypted in memory first. So passwords, keys and open documents sit in memory in readable form. Two things follow. Attackers try to read memory. And investigators copy memory *before* they switch a machine off, because switching it off destroys that evidence. The internet standards document RFC 3227 tells investigators to collect the most short-lived evidence first, and it puts memory ahead of disks.

## Technical example

On Linux you can list processes with `ps aux`. Here is part of a real-looking listing. `%MEM` is the share of memory each process uses.

```text
USER   PID %CPU %MEM COMMAND
root     1  0.0  0.3 /sbin/init
ada   2210  3.1 41.5 /usr/lib/firefox/firefox
ada   2333  0.2  6.0 /usr/bin/libreoffice
root   801  0.0  0.4 /usr/sbin/sshd
ada   2901 96.0  2.1 /tmp/.cache/xmr
```

Read it as a detective. Firefox uses 41.5% of memory, which is normal with many tabs open. The last line is not normal. It runs from `/tmp`, a folder for temporary files, inside a hidden folder (the name starts with a dot), and it is using 96% of a processor. That pattern is typical of a hidden program that uses your computer to earn someone else cryptocurrency.

On your own computer, open **Task Manager** (Windows: Ctrl+Shift+Esc), **Activity Monitor** (Mac) or run `top` (Linux). Sort by memory and find the top three.

## Real-life scenario

A business centre in town has six computers. Customers complain that computer 4 takes a minute to open a document. The owner is about to buy a new one.

You open Task Manager. It has 4 GB of memory, and 3.8 GB is in use. Every customer left a browser open with many tabs. The disk light never stops blinking, because the machine is swapping. Closing the old tabs fixes it in ten seconds, and 4 GB of extra memory costs far less than a new computer.

*What if you had seen memory nearly empty and the processor at 100%, with nobody using the machine?* Then the cause is a program, not a shortage. You would look at which one it is and where it was started from.

*What if the owner pulls the plug on a computer that you suspect is infected?* The infection on the disk is still there, but everything in memory is gone: which programs were running, who they were talking to, perhaps even the key that would unlock the files. If you suspect a crime, disconnect the network cable, leave the power on, and call someone who can copy the memory.

*What if every customer uses the same administrator account?* One person's bad download can change the whole machine for everybody who sits down after them.

## Common mistakes

- Saying "memory" when you mean storage. "My phone memory is full" usually means its storage is full.
- Believing that closing a window always ends the program. Many keep running in the background.
- Thinking a slow computer must have a virus. Check memory, then processor, then disk, before you decide.
- Using an administrator account for daily work.

## Check yourself

1. You type a page in a document and the power fails before you save. Where was the text, and why is it gone?
2. Why does adding memory help a computer that swaps, but not one with a program using 100% of the processor?
3. What stops one program from reading another program's memory?
4. Why might an investigator refuse to switch off a suspicious computer?
5. In the listing above, name three things about the last line that make it suspicious.

## Sources

Composed from *Operating Systems: Three Easy Pieces* (Arpaci-Dusseau, chapters on the introduction, processes and swapping), Crash Course Computer Science episodes 18 and 19, and RFC 3227.
