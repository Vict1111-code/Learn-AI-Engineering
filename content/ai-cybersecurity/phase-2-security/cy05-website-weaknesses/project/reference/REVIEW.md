# Review of the booking site

I read `original.py` on two days, about 6 hours, with `RULES.md` next to it. The rules came first. Where the code did something else, I asked Mrs. Bello, and not myself.

## The map

| Door | Who may (rule) | Who can (old site) | Changes something | Finding |
| --- | --- | --- | --- | --- |
| GET, POST `/login` | everybody | everybody | session | 13, 18, 19 |
| POST `/logout` | signed in | everybody | session | 11 |
| GET, POST `/forgot` | everybody | everybody | resets | 2, 18 |
| GET, POST `/reset` | everybody with a link | everybody who can calculate | password | 2, 15, 16 |
| GET `/` | nurses, managers, own house | the same, but the search goes further | no | 3, 6, 14, 20 |
| POST `/bookings` | own house | any house | bookings | 4, 11 |
| GET `/bookings/<int:number>` | own house | both houses | no | 5 |
| POST `/bookings/<int:number>/change` | own house | both houses | bookings | 5, 11 |
| GET, POST `/bookings/<int:number>/delete` | manager, own house | every account, both houses, with a link | bookings | 5, 10, 12 |
| GET `/export` | manager, own house | everybody in the world | no | 1 |
| GET, POST `/me` | own phone and website | own everything, also the role | users | 4, 17 |
| POST `/me/card` | own card | own card, and the file of others | files | 8 |
| GET `/cards/<path:name>` | owner, manager of the house | everybody in the world | no | 7 |

## How I read

1. The map, with a small program that lists `app.url_map`.
2. Rule by rule through the code: where is it kept? For 7 of 10 rules, the answer was "nowhere".
3. From the sinks backwards: every `execute`, `safe`, `href`, `redirect`, `save`, `send_file`.
4. For each finding: a test first, red for the old site. Then the repair. Then I searched for siblings.

## What I decided

- **One gate instead of 13 checks.** `closed_by_default()` runs before every request. A new page is closed until somebody opens it on purpose.
- **A version for each account**, because a signed session cannot be taken back in any other way without a table.
- The limit for the login counts the *name*. Somebody can use it to lock out Ngozi for five minutes. The clinic has five people in one building: she can call me. For a large site, I would also count addresses.

## What I did not look at

- The computer on which the site will run, its updates, its backup, and the encryption between browser and site.
- The versions of Flask and its helpers. `pip-audit` said "No known vulnerabilities found" on the day of the review. This is true for that day.
- "Sign out" ends the visit only in this browser. A copied session would still work until the next new password.
- Whether two people who save the same booking at the same time lose something. They do. It is not in the rules, but I told Mrs. Bello.
- Files that are really pictures, but broken on purpose. I look only at the first bytes.
- A review finds mistakes. It does not prove that there are no others.
