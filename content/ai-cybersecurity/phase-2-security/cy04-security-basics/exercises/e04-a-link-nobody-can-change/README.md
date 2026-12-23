# E04. A link that nobody can change

**Scenario.** A nurse wants to show *one* note to a doctor who has no account, for one hour. You make a link for it. Everybody can read a link and change it. So what stops the doctor from changing the `7` into an `8`, or one hour into one year?

Not a password and not encryption: a **signature with a secret key**, an HMAC. The note number is allowed to be visible. It is only not allowed to be *changed*.

**Task.** Write two functions. `key` is `bytes`. Times are whole seconds, as from `time.time()`.

1. `make_link(note_id, until, key)` returns `"/share/<note_id>/<until>/<tag>"`. The tag is an HMAC with SHA-256, as hexadecimal text, over the note number *and* the time.
2. `open_link(link, now, key)` returns the note number as an `int` if the link is genuine and not over, and otherwise `None`. At exactly `until`, it is still valid.

`open_link` must never crash, whatever text somebody puts into the address bar.

**Hints.** Put something between the two numbers in the message, such as `f"{note_id}/{until}"`. Compare with `hmac.compare_digest(a, b)`, and give it `bytes`: `tag.encode()`. It refuses text with special characters. Take the link apart with `split("/")`, and look how many parts there are. **Check the tag first**, and only then believe the numbers. `int(...)` accepts surprising things, such as `" 7 "` or `"٧"`. If the tag was checked over the *text as it arrived*, this is no problem.

**What if** you left out the separator? Note `1` until `23456`, and note `12` until `3456`, would both be signed as `123456`. One genuine link becomes another one, with a valid signature. This mistake has been made in real payment systems.

**What if** you used only `sha256(number + time)` without a key? Then the doctor can calculate it too. The recipe is public. Only the key is secret.

**This is a piece of the project.** One of your ten threats may well be "somebody changes something in the address". Now you know the tool against it.
