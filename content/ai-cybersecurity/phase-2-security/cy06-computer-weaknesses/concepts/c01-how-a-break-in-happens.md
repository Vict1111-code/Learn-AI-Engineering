---
id: c01
title: How a break-in happens
minutes: 50
---

## Concept

In films, somebody types very fast, and after ten seconds a green text says "ACCESS GRANTED". Real break-ins are slower and much more boring. They look like a burglar who walks down a street and tries every door handle. One is open. Inside, he finds a key. The key fits the next door.

Two things follow from this, and they are the most hopeful sentences of this module:

1. **A break-in is a chain of steps.** The attacker needs *every* link. You have to break only *one*.
2. **Each step uses something ordinary.** An old program, a reused password, a file that everybody may change. All of these can be found and repaired before anybody comes. That is what you will learn here.

As in Module 5, you stand on the side of the defender. You will not learn to take over computers. You will learn why it works, where the chain is weakest, and how to build a computer where the handles do not turn.

## Deep dive

**The links of the chain.** Security people all over the world use a common list, called **MITRE ATT&CK**. It collects what real attackers have really done, and gives each goal a name. In simple words:

| Goal | The burglar | On a computer |
| --- | --- | --- |
| **Get in** (initial access) | an open window | an old program on the internet, a stolen password, a wrong click |
| **Run something** (execution) | uses his hands | starts a program of his own |
| **Stay** (persistence) | copies the key | a new account, a job that starts every night |
| **Get more rights** (privilege escalation) | finds the master key | from a small account to the administrator |
| **Look around** (discovery) | opens drawers | which computers, which files, which people |
| **Move on** (lateral movement) | through the connecting door | from the reception computer to the server |
| **Reach the goal** (impact, exfiltration) | carries out the safe | copies the data, encrypts it, demands money |

Not every attack uses every link, and the order can change. But look at the table with a defender's eye: *for every line, there is something you can do that is cheap and boring.*

**How do they get in?** We do not have to guess. Every year, Verizon collects thousands of real cases. In the report of 2026, with cases until October 2025, the most common first step was **a weakness in a program: 31%**. A trick by email or message ("phishing") was the start in 16%, and stolen passwords in 13%. It was the first time in 19 years that old holes in programs were in front. This is why lesson 2 is about updates and not about secret agents.

**Layers.** No wall is perfect. So we build several, of different kinds. This is called **defence in depth**. The important word is *different*. Three firewalls of the same company fall over the same mistake.

With numbers, you can see why this helps. Imagine that each layer stops 80% of the attacks that reach it, and that the layers have nothing in common:

```python
attacks = 1000
for layer in ["updates", "second factor", "few rights", "alarm"]:
    attacks = attacks * 0.2
    print(f"after {layer:<14} {attacks:6.1f} of 1000 are left")
```

It prints:

```text
after updates         200.0 of 1000 are left
after second factor    40.0 of 1000 are left
after few rights        8.0 of 1000 are left
after alarm             1.6 of 1000 are left
```

*Is this true in real life?* Not exactly. Layers are never completely independent, and nobody knows the 80%. The numbers are invented, but the direction is right: four ordinary walls beat one perfect wall that does not exist.

**Which wall next?** You never have money for everything. So ask, for each protection: *how many chains does it break that are still open?* A second very good lock on a door that is already locked is worth nothing. You will write this as a program in E01.

**Assume that one wall will fall.** For each computer, ask: "If somebody has this one, what else does he have?" If the honest answer is "everything", then the next job is not a higher outer wall. It is a wall *inside*.

## Technical example

Here is a small model. Each chain is a list of steps. Each protection stops certain steps. Which chains are still open?

```python
CHAINS = {
    "old web server":  ["hole in a program", "file that everybody may change", "copy the data"],
    "stolen password": ["password without second factor", "administrator for everything", "copy the data"],
    "lost laptop":     ["disk without encryption", "copy the data"],
}
PROTECTIONS = {
    "weekly updates":  {"hole in a program"},
    "second factor":   {"password without second factor"},
    "disk encryption": {"disk without encryption"},
    "fewer rights":    {"file that everybody may change", "administrator for everything"},
}

def still_open(have):
    stopped = set().union(*(PROTECTIONS[name] for name in have))
    return [name for name, steps in CHAINS.items() if not stopped & set(steps)]

print("nothing:       ", still_open([]))
print("fewer rights:  ", still_open(["fewer rights"]))
print("both:          ", still_open(["fewer rights", "disk encryption"]))
```

It prints:

```text
nothing:        ['old web server', 'stolen password', 'lost laptop']
fewer rights:   ['lost laptop']
both:           []
```

"Fewer rights" costs no money, and it breaks two chains of three. The chain is cut in the *middle*, not at the door. The attacker gets in, and stands in a small room without a second door.

*What if you ask only "how do we keep them out"?* Then you look only at the first link, and you never see the cheapest solution.

*What if a step is missing in your model?* Then the program says "closed" about a chain that is open. A model is as good as the people who made it. Do it together with others, as in Module 4.

## Real-life scenario

In 2017, one of the great credit agencies of the world, Equifax, lost the data of about 147 million people. The first link was a web program with a known hole. The repair had been public for about two months.

*What if they had installed the repair?* This chain would have ended at the first link. They had even sent an email about it. It did not reach the right person, and nobody checked afterwards whether it was done.

*What if the first link had held for nobody, but the second had?* The attackers found user names and passwords in a file that was not protected, and went from one database to dozens. With fewer rights and no passwords in files, it would have been a small accident in one corner.

*What if somebody had looked?* There was a machine that examined the traffic. It had seen nothing for months, because its certificate had expired. On the day when somebody renewed it, the alarm came immediately.

Three ordinary, boring things. Each one alone would have been enough. Not one of them needed a genius.

*And a small clinic?* It has the same three links, with fewer computers. That makes it easier, not more difficult.

## Common mistakes

- "We are too small to be interesting." Most attackers try all doors, by program. They do not read the sign.
- Thinking only about the outer door.
- Buying a product for a link that is already closed.
- Two layers with the same weakness, for example two systems with the same password.
- A repair that is ordered, and never checked.
- Believing that one step (somebody clicked!) is "the fault". A chain had six more links.

## Check yourself

1. Why does the defender have an advantage if an attack is a chain?
2. Explain "get more rights" and "move on" with a school building.
3. Why are two identical locks weaker than two different ones?
4. Somebody in your clinic clicks on a bad link. Name three later links that you could still break.
5. The report says 31%, 16% and 13%. What should a small organisation do first, and why?

## Sources

Composed from the MITRE ATT&CK knowledge base, the *2026 Data Breach Investigations Report* by Verizon, and the public reports about Equifax by the US House of Representatives and the Government Accountability Office. The chains in the example are invented.
