# Threat model of Ward Notes

## 1. What are we working on?

```text
 internet / café          .        clinic computer                      . drawer
                          .                                             .
 browser  --password--->  .  app.py  --SQL with ?-->  notes.db  --copy-->.  USB disk
          <--pages------  .    |                                        .
                          .    +--time, address-->  server log          .
                          .                                             .
```

The dotted lines are trust boundaries.

## 2. What can go wrong?

See `model.json`, twelve threats. Repudiation gave the least: with notes that only one person can see, there is little to deny.

## 3. What are we going to do about it?

Each threat has an answer, a person and a status. One is accepted.

## 4. Did we do a good job?

The tests of the site, `proof.md`, and three scans. We look again when somebody leaves, and every six months.
