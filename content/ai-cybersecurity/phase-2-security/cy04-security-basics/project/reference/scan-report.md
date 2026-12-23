# What is open on my computer

From 127.0.0.1, so I see what programs on this computer can reach, and not what the network can reach.

| Port | Program | How do I know? | Who needs it? |
| --- | --- | --- | --- |
| 631 | CUPS, for printing | Nmap asked, and `ss -tlnp` agrees | I do |
| 5000 | my notes site | Nmap only guessed "upnp". I started it myself, and the answer says Werkzeug | the test |

A scan does not see programs that only connect to the outside, and not whether a site is well built.
