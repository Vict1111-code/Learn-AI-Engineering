# E08. Somebody else's note

**Scenario.** A developer has finished a notes site for another clinic. "It is secure," he says. "You need a password for everything." You have ten minutes to look at it before it goes live, with real nurses and real notes.

The code is in the starter. It works. Every page asks for a login. And any nurse can read, change and delete the notes of every other nurse, including the manager.

**Task.** Find and repair the weaknesses. There are **six**. Change as little as possible: everything that works today must still work.

Look at each route and ask the three questions from lesson 6: *who is this? may they do this? to this thing?* And one more: *where does this value come from, and who was able to choose it?*

**What must be true at the end:**

- Without a login, every route except `/as/<name>` redirects to `/login`. (`/as/<name>` is only a stand-in for a real login, to keep the exercise short. Leave it as it is.)
- A note that belongs to someone else behaves **exactly** like a note that does not exist: 404.
- A new note always belongs to the person who is signed in, whatever the form says.
- Nothing can be deleted with a GET.
- What is written in a note can never become part of the page's code.
- An error never shows the inside of the program.

**Hints.** Compare the routes with each other. The developer did it right in one place, and forgot it in others. One weakness is in a field that the page does not even show. Another one is a missing check that causes a crash.

**What if** you repaired it by hiding the links to other people's notes? Look at the tests: they never click on a link. They write the address.

**This is a piece of the project.** The tests here are the most valuable ones of the course. You will write your own version of them.
