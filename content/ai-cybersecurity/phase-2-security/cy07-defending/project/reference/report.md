# Incident report: Kola Pharmacy, the night of 12 to 13 February 2027

Lab seed 7. All people, addresses and files in this report are made up for training.

## Summary

Somebody guessed the password of **tunde** by password spraying against jump-01 from **198.51.100.48**, and used the same
password for the cloud console, where there was no second factor. In the next two hours, they opened the storage bucket
**kola-prescriptions** to everybody and read 33 prescriptions from outside, made a spare key for a service account, and
started a program on the till server pos-01 that called home every 45 seconds. At 03:13 UTC, that program deleted the
shadow copies of pos-01 and locked its files. The chatbot was also given hidden orders in a product review, and tried
to send the customer list away. The tool layer refused, so we believe no customer list left.

Prescriptions of real customers were read by an outsider. This is the worst part, and the owner must decide today
whether the data protection authority has to be told.

## Timeline

All times are UTC. The full list, with an event for each line, is in timeline.csv.

| Time | What happened |
| --- | --- |
| 21:42 | Seven probes against the shop's website from 198.51.100.48. All were refused |
| 22:23 | Password spraying on jump-01: 13 names, one try each, about one a minute |
| 22:41 | tunde's password works from the same address |
| 22:52 | Console login as tunde, without a second factor |
| 22:59 | A new access key for backup-svc |
| 23:06 | kola-prescriptions is opened to everybody |
| 23:12 to 23:15 | 33 prescriptions are read without an account |
| 23:22 | winupd.exe starts from tunde's Temp folder on pos-01, and a scheduled task brings it back every 30 minutes |
| 23:24 | pos-01 begins to call cdn-upd4te.test every 45 seconds |
| 23:32 | The chatbot tries to export and mail the customer list after it read a review posted by the same address |
| 03:13 | The shadow copies on pos-01 are deleted |
| 03:22 | The ransom note is opened on pos-01's desktop |

## How it was detected

The till could not open its price list in the morning. That is how we learned of it, eight hours late. Everything below
was found afterwards, in the logs that we already had.

- **hunt.py** found the spraying: one address that tried 13 different names in 20 minutes. A single failed login
  looks like a typo, so no rule for one line can see this. The same hunt found the calls home: 325 connections from
  pos-01 to one name, with gaps that differ by less than a tenth. Our own backup is just as regular, so the hunt
  ignores connections inside our network.
- **Sigma rules** in detections/ see the console login without a second factor, the new key for a service account, the
  bucket that was opened, the anonymous reads, the program from Temp, the scheduled task, the deleted shadow copies,
  the probes against the website and the chatbot's tool calls. Each rule was tested on two nights: it must fire on
  the incident and on nothing ordinary.
- **YARA rules** recognise the ransom note and the loader by the settings that it carries, and not by its hash. The IT
  newsletter quotes the name of the note, and the backup readme talks about locked files, so the rules need three of
  their strings together.
- **Suricata rules** see the website probes in any night, and the beacon domain of this night. The domain rule is an
  indicator: it helps to look for other computers, but the next attacker will use another name.

## Response

**Contain (done on the morning of the 13th):** closed kola-prescriptions; switched on Block Public Access for the
account; disabled tunde's password and console access; deleted the new key of backup-svc and rotated its old key;
took pos-01 off the network, without switching it off, so that its memory could still be examined; blocked
cdn-upd4te.test and its address at the firewall; allowed SSH on jump-01 only from the office network.

**Eradicate:** pos-01 is rebuilt from a clean image, not cleaned. Every other computer was checked with the same rules,
and none of them called the beacon domain or ran anything from a Temp folder.

**Recover:** pos-01's files came back from the SafeBackup copy that is kept outside the computer. The till worked
again at 14:00 on the 13th. Nobody paid.

**Tell:** the owner and the pharmacist in charge were told on the morning of the 13th. The 33 prescriptions are listed
by name, so that the owner and a lawyer can decide about the authority and about the customers.

## What we do not know

- How tunde's password was chosen. It was guessed in one try, so it was probably on a list of common passwords.
- What winupd.exe did on pos-01 between 23:22 and 03:13 apart from calling home. We have only the start of programs,
  not their files or their memory. The copy of pos-01's memory may answer this.
- Whether the chatbot's refusal was complete. We see the tool calls, and the refusal comes from the tool layer, but we
  have no log of what the chatbot said to the customer.
- Whether the attacker used the new key of backup-svc. There is no event for it before we deleted it.

## Lessons

1. The worst step was the easiest to stop: a second factor for every person. One rule would have ended the night at
   22:52.
2. A password that works for SSH and for the cloud is one password for everything.
3. We had every log that we needed, and nobody looked at them. A hunt and nine rules now run every hour, and the
   results go to Emeka's phone.
4. Our backup outside the computer saved the till. We will test a restore every month.
5. The chatbot was saved by its permissions, not by its judgement. Instructions found in a review must never be able
   to choose a tool.
