# E03. Which doors are open?

**Scenario.** You will soon start a website on your own computer. Before and after, you want to know which doors are open. You build your own small scanner, with the most important safety rule built in, so that not even you can break it by accident.

This page cannot open real network connections. So your function receives the "knock" from outside, as a function called `connect`. In your real terminal, you will pass a real one. This is a useful trick: code that receives its tools is easy to test.

**Task.** Write `scan(host, ports, connect)`:

- `connect(host, port)` tries to connect. It returns if somebody opened, or raises an error.
- Return a dictionary: each port, and `"open"`, `"closed"` or `"filtered"`.
  - no error: `"open"`
  - `ConnectionRefusedError`: `"closed"`
  - `TimeoutError`: `"filtered"`
- Any other error is a surprise. Do not catch it.
- **Only your own computer is allowed**: `127.0.0.1` or `localhost`. For any other host, raise a `PermissionError` *before* you knock even once.
- A port must be a whole number from 1 to 65535. Otherwise raise a `ValueError`, also before the first knock.
- If a port is in the list twice, knock only once.

**Then, in your real terminal**, try it with this. Start `python3 -m http.server 8000 --bind 127.0.0.1` in a second terminal, and stop it again:

```python
import socket
from solution import scan

def knock(host, port):
    socket.create_connection((host, port), timeout=1).close()

print(scan("127.0.0.1", [22, 80, 5000, 8000], knock))
```

**What if** you checked the host only after the loop? The packets are already in somebody else's network. A safety rule that comes after the action is a diary.

**What if** you caught every error and called it `"closed"`? The network cable falls out, and your report says "all doors closed, very safe".

**This is a piece of the project.** The project's site must listen only on your own computer, and this is how you prove it.
