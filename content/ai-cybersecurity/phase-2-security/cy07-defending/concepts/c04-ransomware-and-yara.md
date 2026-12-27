---
id: c04
title: Ransomware, and recognising files with YARA
minutes: 60
---

## Concept

Ransomware locks a company's files and asks for money to unlock them. Today it is a business with departments: one
group sells access to companies, another runs the locking software, a third negotiates. Most attacks follow a chain
that you already know from lesson 1, and each link leaves its own traces:

1. **Access:** a stolen password, an unpatched server on the internet, a phishing mail.
2. **A foothold:** a small program, a *loader*, is started and made permanent, often with a scheduled task.
3. **Looking around:** which computers, which shares, where are the backups?
4. **Stealing first:** files are copied out, so that the company can be threatened twice: "pay, or we publish".
5. **Removing the way back:** shadow copies are deleted, backup software is stopped, backups that can be reached are
   deleted.
6. **Locking:** files are encrypted and renamed, and a note is left in every folder.

Step 6 is what everybody sees. Steps 2 to 5 take hours or days, and that time is the defender's chance.

**YARA** is a language for recognising files. A YARA rule describes what a family of files contains: certain words,
certain bytes, a size. Antivirus companies, incident responders and researchers share YARA rules the way detection
teams share Sigma rules. Where Sigma looks at *events*, YARA looks at *files* and memory.

## Deep dive

**Why not just a hash?** A hash (SHA-256) identifies one exact file. It is perfect for "is this the file from the
report?" and useless for "is this a file of the same family?". The authors repack their program for every victim, so
every victim gets a new hash. What stays the same is what the program *needs*: its own header, the settings it
carries, the text of its note.

```python
import hashlib

sample_1 = b"KLAB\x01\x00" + b"\x13\x37" + b"beacon=cdn-upd4te.test\x00ext=.locked\x00"
sample_2 = b"KLAB\x01\x00" + b"\x42\x42" + b"beacon=cdnsync-edge.example\x00ext=.locked\x00"

for s in (sample_1, sample_2):
    print(hashlib.sha256(s).hexdigest()[:16], s.startswith(b"KLAB\x01\x00"), b"ext=.locked" in s)
```

It prints:

```text
6b28027419f24d1d True True
663700b686b9531c True True
```

Two different hashes, one family. A rule for the header and the settings recognises both.

**A YARA rule** has three parts:

```text
rule KolaLab_LoaderConfig
{
    meta:
        description = "The loader of the lab: its own header and the settings that it carries"
    strings:
        $magic = { 4B 4C 41 42 01 00 }
        $c_beacon = "beacon="
        $c_ext = "ext=.locked"
        $c_note = "note=READ_ME_TO_RECOVER"
    condition:
        $magic and 2 of ($c_*)
}
```

- `strings` are what to look for: text in quotation marks (with `nocase` for any capital letters), or bytes in hex,
  where `??` stands for any byte.
- `condition` says how many must be there: `any of them`, `all of them`, `2 of ($c_*)`, combined with `and`, `or`,
  `not`, and facts like `filesize < 10KB`.

**The hard part is the same as in Sigma: ordinary files.** A rule for the word `encrypted` fires on the backup
software's manual. A rule for the name `READ_ME_TO_RECOVER.txt` fires on the IT newsletter that warns staff about it.
So a good rule needs **several** things together, which only the family has. In the project, the self-check scans an
IT newsletter and a backup manual that were written to catch careless rules.

**Traces of the chain in logs, and what stops each link:**

| Link | Trace | What stops it |
| --- | --- | --- |
| Foothold | a program from `AppData\Local\Temp`, a new scheduled task | allow programs only from Program Files on servers |
| Stealing | large uploads, a storage bucket opened, a new sync tool | limit what each account can read, watch outgoing data |
| Way back removed | `vssadmin delete shadows`, `wbadmin delete`, backup service stopped | backups that the attacker cannot reach: offline or immutable |
| Locking | hundreds of renames per minute, notes in every folder | good backups, tested, and a plan to restore |

The last column is the answer to the business question. Detection shortens the attack, but only a backup that the
attacker could not delete, and that somebody has actually restored before, saves the files.

## Technical example

A small ransom-note rule, tried on the note and on two ordinary files that use the same words:

```python
note = b"YOUR FILES ARE LOCKED.\nAll files on this computer now end in .locked.\nYour ID: K-48213\nDo not call the police.\n"
newsletter = b"A pharmacy lost its files. The note was called READ_ME_TO_RECOVER.txt. Files that end in .locked are not lost if we have backups.\n"
manual = b"SafeBackup 4.2. Your backups are encrypted. Locked files are skipped and tried again later.\n"

strings = [b"your files are locked", b"end in .locked", b"your id: k-", b"do not call the police"]

def ransom_note(data, need):
    found = sum(s in data.lower() for s in strings)
    return found >= need and len(data) < 10 * 1024

for need in (1, 3):
    print(f"need {need}:", [name for name, data in [("note", note), ("newsletter", newsletter), ("manual", manual)] if ransom_note(data, need)])
```

It prints:

```text
need 1: ['note', 'newsletter']
need 3: ['note']
```

With one string, the warning to staff is "ransomware". With three, only the note is.

## Real-life scenario

At 03:13, the till server runs `vssadmin.exe delete shadows /all /quiet`. Nine minutes later, a note opens on the
desktop. The antivirus collects two files: the note, and a file called `winupd.bin` that nobody knows. Emeka asks:
"Is it on the other two branches too?"

A hash of `winupd.bin` answers: "this exact file is not on the other branches". A YARA rule for its header and
settings answers the real question: "nothing of this family is on the other branches".

*What if the shadow copy rule from lesson 3 had woken Emeka at 03:13?* He would have had nine minutes before the files
were locked, and four hours after the first call home, the loader was already there. Unplugging the till server's
network cable at 03:14 would have saved most files, and every minute counts.

*What if the backup had been on a share that the till server could write to?* The attacker, with the till's rights,
deletes it in step 5. The backup that saved Kola was kept by the backup agent on another computer, and the till could
not delete it.

*What if Kola paid?* There is no promise that the key works, or that the stolen copies are deleted, and the company is
now known as one that pays. Most authorities advise against paying, and in some countries paying certain groups is
illegal. That is a decision for the owner and a lawyer, not for IT alone.

## Common mistakes

- Rules for one word. Ordinary files use the same words.
- Only hashes. They recognise one file, not a family.
- Strings that the attacker changes for each victim: the address, the victim id.
- Backups that the attacked computer can reach and delete.
- A backup that nobody has ever restored. It is a hope, not a backup.
- Treating the note as the start of the attack. It is the end.

## Check yourself

1. Why do two samples of one family usually have different hashes?
2. What is wrong with a YARA rule whose condition is `any of them`, if one string is `".locked"`?
3. Name the step of the ransomware chain where `vssadmin delete shadows` belongs, and why it comes before the locking.
4. Which kind of backup survives an attacker with administrator rights on the server?
5. The rule fires on a file in the IT department's share. What do you check before you call it an incident?

## Sources

Composed from the YARA documentation ("Writing YARA rules"), the joint CISA and partners #StopRansomware Guide, MITRE
ATT&CK T1486 (Data Encrypted for Impact) and T1490 (Inhibit System Recovery), and NIST's guidance on ransomware risk
(NIST IR 8374).
