---
id: c06
title: Permission and reports
minutes: 55
---

## Concept

The same command, `nmap`, on the same computer, can be a job or a crime. The difference is one sheet of paper.

**Permission** comes before the test. It is written, it names the systems, it has dates, and it is signed by somebody who is *allowed* to give it.

**The report** comes after the test. It is the only thing that the customer receives. If a finding is not understood, it will not be repaired, and then your work was for nothing.

Between these two sheets of paper lies everything technical that you learn in this course. Beginners love the middle. Professionals are paid for both ends.

*A note: this lesson explains principles. It is not legal advice. Laws differ, and they change. Read the one of your country, and for real jobs, ask a lawyer.*

## Deep dive

**What the law looks at.** The details are different everywhere, but the centre is almost always the same word: *authorization*.

| Where | Law | The core, in simple words |
| --- | --- | --- |
| Nigeria | Cybercrimes (Prohibition, Prevention, etc.) Act 2015, section 6, amended 2024 | intentional access to a computer without authorization, or beyond it |
| United Kingdom | Computer Misuse Act 1990, section 1 | trying to get access that you know is unauthorized |
| United States | Computer Fraud and Abuse Act, 18 U.S.C. § 1030 | access without authorization, or more than you were authorized for |
| Many countries | national laws that follow the Council of Europe's *Budapest Convention*, article 2 | illegal access |

Notice what is **not** in the table:

- "But I did no damage." In many countries, access alone is enough.
- "But the door was open." An unlocked house is not an invitation.
- "But I wanted to help." Your intention may make the punishment smaller. It does not make you authorized.
- "But I am only learning." Learn on your own systems.

**Your homework for this lesson:** find the computer crime law of the country where you live. Read the section about unauthorized access. Write the name, the section and the link into your notes. If the computer you test stands in *another* country, that country's law can apply too.

**Seven things in a good permission.**

1. **Who gives it**, and why this person may. The receptionist cannot allow a test of the server. *Can the clinic itself allow it, if a hosting company owns the computer?* Often you need both.
2. **Who tests**, by name.
3. **What exactly**: addresses, names, accounts. "Our network" is not enough.
4. **What is excluded.** The heart monitor. The neighbour's address, which is one number away.
5. **When**: first day, last day, hours, time zone.
6. **What is allowed.** Scanning, yes. Guessing passwords? Changing data? Sending false emails to the staff? Each needs its own yes.
7. **What happens if something goes wrong**: whom you call, day and night, how data is handled, and when it is deleted.

Together, these are often called the *rules of engagement*. The rule that is not on paper: **if you are not sure whether something is in scope, it is not. Stop and ask.** One telephone call has never ended a career.

**During the test: keep a diary.** Time, from which address, which command, what happened. If the server crashes at 14:10, everybody will look at you. "At 14:10 I was writing, my last command was at 13:52" is worth more than any contract.

**Stop at the first proof.** You want to show that you can read other people's notes. Read *one*, preferably one that you made yourself with a second test account. Not all 400. Enough to prove it is enough.

**If you find something by accident**, outside a job: do not go deeper. Write down what you saw. Look for a contact, often in a file `/.well-known/security.txt` on the website. Tell *them*, privately, and not the internet. This is called **coordinated disclosure**. Never write "pay me, or I will publish it". From that sentence on, it is blackmail.

**A finding that gets repaired** has six parts:

| Part | Good | Bad |
| --- | --- | --- |
| **Title** | "Any nurse can read every note" | "IDOR in /notes/<id>" |
| **What it means for you** | "Private notes about patients and salaries can be read by all 14 staff" | "Broken access control" |
| **How bad**, with a reason | "High: needs only a login and a changed number" | "Critical!!!" |
| **How to see it yourself** | three exact steps | "easily exploitable" |
| **Proof**, with the secrets blacked out | one screenshot, names hidden | a table with 400 real notes |
| **How to repair it** | "Add the owner to the question in `get_note`. Then this test turns green: ..." | "Improve security" |

Order the findings by risk and not by when you found them. Begin the whole report with **one page without a single technical word**, because the person who decides about the money will read exactly this page and no other.

And write what you did *not* test. "We found nothing else" is only honest together with "we did not look at the telephones, the camera, and everything after Friday".

**The report is dangerous.** It is a map of all the holes, with instructions. Send it encrypted, the key by another way, to named people, and agree on when it will be deleted.

## Technical example

Permission can be data, and then your tools can obey it. The `ipaddress` module knows networks:

```python
from datetime import date
from ipaddress import ip_address, ip_network

permission = {
    "networks": ["192.168.1.0/28"],
    "excluded": ["192.168.1.10"],               # the heart monitor
    "from": "2027-01-04", "to": "2027-01-08",
}

def may_scan(address, day):
    ip = ip_address(address)
    if ip in [ip_address(x) for x in permission["excluded"]]:
        return "NO: excluded"
    if not any(ip in ip_network(n) for n in permission["networks"]):
        return "NO: not in the permission"
    if not date.fromisoformat(permission["from"]) <= day <= date.fromisoformat(permission["to"]):
        return "NO: wrong day"
    return "yes"

for address, day in [("192.168.1.5", date(2027, 1, 5)), ("192.168.1.10", date(2027, 1, 5)),
                     ("192.168.1.20", date(2027, 1, 5)), ("192.168.1.5", date(2027, 1, 9))]:
    print(f"{address:<13} {day}  {may_scan(address, day)}")
```

It prints:

```text
192.168.1.5   2027-01-05  yes
192.168.1.10  2027-01-05  NO: excluded
192.168.1.20  2027-01-05  NO: not in the permission
192.168.1.5   2027-01-09  NO: wrong day
```

`/28` means the 16 addresses from `.0` to `.15`. So `.20` is outside, although it looks like it belongs to the same office. Nobody sees that in his head at 6 in the evening. The program does.

*What if the check comes after the scan?* You know the answer from Module 3: then it is a diary, and not a lock.

## Real-life scenario

A student finds a mistake in his university's website: with a changed number, he sees other students' marks. He wants to help. He writes a script, downloads all 12,000 records "as proof", and sends an email to the whole faculty: *"Your security is a joke. See attachment."*

He is right about the mistake. Two weeks later, he has no place at the university, and a letter from the police.

*What if he had stopped at the first record?* He could have proved the same thing, with one number changed.

*What if he had written to one person?* "Dear Ms. Adeyemi, on 4 May at 16:20 I noticed that... I saw one record, I have not kept it, and I have told nobody. The steps are below. I am happy to help you check the repair." Such letters have started careers.

*What if the university had published a policy, "you may test these systems, in this way"?* Then he would have had permission, in writing, before he began. More and more organisations do this. It is called a *vulnerability disclosure policy*. Read it to the end: it is a permission with a scope, like any other.

*And if nobody answers?* Wait, and write again. After some weeks, a national computer emergency team (often called a CERT) can help you to reach them.

## Common mistakes

- "He said it was okay." On the telephone. To whom, for what, until when?
- A permission from someone who does not own the system.
- "Only quickly" testing the address next to it.
- Taking more data than the proof needs.
- A report full of tool output. The tool's output belongs in the appendix.
- Real passwords, names or patients in the report.
- Not saying what was not tested.
- Making people feel stupid. The person who made the mistake is usually the one who must repair it, and you need him.

## Check yourself

1. Name the seven parts of a permission.
2. Your cousin owns a shop, and the website is hosted by a company. Who must agree?
3. The scan shows a computer that is not in the permission, and it is wide open. What do you do?
4. Turn this into a good title: "Missing rate limiting on the authentication endpoint."
5. Which law applies where you live? Name and section.

## Sources

Composed from NIST SP 800-115 (*Technical Guide to Information Security Testing and Assessment*, with its template for rules of engagement), the legal chapter of the Nmap book, Professor Messer's lesson on penetration testing, and the laws in the table: the Nigerian Cybercrimes Act 2015, the UK Computer Misuse Act 1990 on legislation.gov.uk, 18 U.S.C. § 1030, and the Budapest Convention. The student in the scenario is invented.
