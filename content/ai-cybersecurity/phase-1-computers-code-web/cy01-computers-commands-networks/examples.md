# Worked examples: from evidence to an answer

Every example starts with a real question that someone asked. Read the question, guess how you would answer it, then read on.

## Example 1. Technical: who is trying to get in?

**The question.** "Is someone attacking our server?"

```bash
cat > auth.log <<'LOG'
Jan 11 03:00:01 shop sshd[70]: Failed password for root from 198.51.100.4 port 4001 ssh2
Jan 11 03:00:02 shop sshd[70]: Failed password for root from 198.51.100.4 port 4002 ssh2
Jan 11 03:00:03 shop sshd[70]: Failed password for test from 198.51.100.4 port 4003 ssh2
Jan 11 03:00:09 shop sshd[71]: Accepted password for test from 198.51.100.4 port 4004 ssh2
LOG
grep -c "Failed password" auth.log
grep "Accepted" auth.log | cut -d' ' -f3,9,11
```

It prints:

```text
3
03:00:09 test 198.51.100.4
```

The first number says three attempts failed. The second line is the real news: the *same address* then **succeeded**, as the user `test`. Counting failures would have told you "a small attack, ignore it". Checking for a success after the failures tells you that somebody is inside.

**What if you had looked only at the failures?** You would have reported "three failed logins" and gone home while the attacker was still connected.

**What to do now.** Disconnect the server from the network but leave it on, save the logs, disable the account `test`, and find out why an account with an easy password existed at all.

## Example 2. Technical: the same question, asked of a folder

**The question.** "Can other staff read the salary file?"

```bash
mkdir -p office
echo "Musa 150000" > office/salaries.txt
echo "Closed on Sunday" > office/notice.txt
chmod 644 office/salaries.txt office/notice.txt
stat -c '%a %n' office/salaries.txt
chmod 600 office/salaries.txt
find office -type f -perm /004
```

It prints:

```text
644 office/salaries.txt
office/notice.txt
```

Before the change, everyone could read it (`644`). Afterwards, the search for "readable by others" shows only the notice, which is meant to be public. Notice the last step: **run the same search again after a fix.** A fix that you did not check is only a hope.

## Example 3. Real life: the business centre and the shared computer

Amina prints her visa documents at a business centre. She logs in to her email on computer 3, downloads the PDF, prints it, closes the browser window and leaves.

What is still on computer 3?

- **On storage:** the PDF in the Downloads folder. Anyone can open it. It holds her passport number, her address and her photo.
- **In the browser:** possibly her session *cookie*. Closing the window does not log you out. The next customer opens the email site and is Amina.
- **In memory:** very little that matters after a restart.

**What if she had pressed "Log out"?** The site would have cancelled that cookie, and a copy of it would be useless.

**What if she had used a private window?** The browser would have deleted the cookie and the history when she closed it. The PDF would *still* be in Downloads, because a private window does not remove files that you saved.

**What should the owner do?** Give each customer a guest account that is wiped when they leave. One setting on his side protects every Amina, including those who have never heard the word cookie.

This single story uses lesson 1 (memory and storage), lesson 4 (who can read a file) and lesson 6 (cookies).

## Example 4. Real life: "the network is slow"

A school's internet becomes unusable every day at 11:00. The provider says the line is fine. The headteacher wants to pay for a faster one.

You look in order, from the nearest thing outward:

1. One slow computer, or all of them? *All.* So it is not that computer.
2. Can you reach the router quickly? `ping 192.168.1.1` answers in 2 ms. *So the inside network is fine.*
3. Can you reach the outside? `ping` to an outside address takes 900 ms at 11:00 and 40 ms at 12:00. *So the line is full at 11:00.*
4. Who fills it? The router's page lists devices. One phone has downloaded 40 GB this week.

The answer costs nothing: a limit for each device on the student Wi-Fi.

**What if they had bought the faster line?** The same phone would have filled it as well, and the school would pay more every month for the same problem.

**The lesson.** Do not guess and do not buy. Ask a question that cuts the problem in half, answer it with evidence, and repeat.

## Example 5. Technical: a pipe that lies

**The question.** "Which page do visitors open most?"

```bash
printf '/home\n/pay\n/home\n/pay\n/home\n' > pages.txt
echo "without sort:"
uniq -c pages.txt | sort -rn | head -n 1
echo "with sort:"
sort pages.txt | uniq -c | sort -rn | head -n 1
```

It prints:

```text
without sort:
      1 /pay
with sort:
      3 /home
```

Both commands ran without any error. The first gave a confident and wrong answer. `uniq` only joins lines that are next to each other.

**What if this were a list of attackers?** You would block the wrong address and leave the busiest one alone. Whenever you write a new pipe, test it on five lines whose answer you already know.
