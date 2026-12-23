---
id: c03
title: Ports from the inside
minutes: 45
---

## Concept

In Module 1 you looked at doors from outside. Now you build one.

A **server** opens a door, called a port, and waits. A **client** knocks. When the server answers, both have a line on which they can send bytes in both directions. The object in Python that holds one end of that line is called a **socket**.

A server does four things, always in this order:

1. **bind**: "I want door 8000."
2. **listen**: "The door is open."
3. **accept**: wait until somebody knocks. You get a new socket, only for this visitor.
4. **receive and send**: talk, and close.

A client does one: **connect**.

Everything on the internet is built on this: web servers, email, games, and the program with which an attacker controls a stolen computer. Once you have seen it from the inside, it is not magic any more.

## Deep dive

These programs open real ports, and that is not possible inside a web page. **Run the examples of this lesson in your real Linux terminal.** Save each one in a file, for example `ports.py`, and start it with `python3 ports.py`.

**A server and a client in one file.** Normally they are two programs, often on two computers. Here the server runs in a *thread*, which means "at the same time, next to the rest", so that you can see both sides together:

```python
# Run this in your real terminal, not on this page.
import socket
import threading

server = socket.create_server(("127.0.0.1", 0))       # 0 means: give me any free port
port = server.getsockname()[1]

def serve_one():
    line, address = server.accept()                   # waits here until somebody connects
    with line:
        question = line.recv(1024).decode()
        line.sendall(f"You said: {question}".encode())

threading.Thread(target=serve_one).start()

with socket.create_connection(("127.0.0.1", port), timeout=3) as line:
    line.sendall(b"hello")
    print(line.recv(1024).decode())
server.close()
```

It prints:

```text
You said: hello
```

`b"hello"` and `.encode()` are there because a network carries **bytes** and not text. `.decode()` turns them back.

**127.0.0.1 or 0.0.0.0?** You read about this in Module 1. Here is where it is decided: in the first part of the address that you give to `create_server`. `127.0.0.1` means that only programs on this computer can connect. `0.0.0.0` means every network that the computer is on. One small text in one line of code decides whether the whole building can reach your database. Always start with `127.0.0.1`.

**HTTP is only text on a line.** Python has a small web server built in. We start it, and then we speak HTTP to it *by hand*, without a browser:

```python
# Run this in your real terminal, not on this page.
import socket
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

class Hello(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(f"You asked for {self.path}".encode())
    def log_message(self, *arguments):
        pass

server = HTTPServer(("127.0.0.1", 0), Hello)
threading.Thread(target=server.handle_request).start()

with socket.create_connection(server.server_address, timeout=3) as line:
    line.sendall(b"GET /appointments HTTP/1.0\r\nHost: localhost\r\n\r\n")
    answer = b""
    while piece := line.recv(1024):
        answer += piece
server.server_close()

lines = answer.decode().split("\r\n")
print(lines[0])
print(lines[-1])
```

It prints:

```text
HTTP/1.0 200 OK
You asked for /appointments
```

You were the browser. This is important for security: **a server cannot know that a browser sent the request.** A form with a rule such as "maximum 2 packs" exists only in the page. Anybody can open a socket and write whatever they like.

**What a port scanner does.** It tries to connect. There are three possible answers:

| What happens | Python says | It means |
| --- | --- | --- |
| the connection works | nothing, you have a socket | **open**: somebody is listening |
| refused at once | `ConnectionRefusedError` | **closed**: the computer is there, but nobody is listening |
| silence | `TimeoutError` | **filtered**: probably a firewall throws your packets away |

**Limits.** `accept` in the first example serves one visitor and stops. A real server must serve many at the same time, must close slow visitors, and must limit how much it reads. A client that connects and then says nothing at all can block a simple server. For that reason you do not write your own web server for real work. You use a tested one. In the next lesson, that is Flask.

## Technical example

A small scanner, and a server for it to find. It refuses every address except your own computer:

```python
# Run this in your real terminal, not on this page.
import socket

def state_of(port, host="127.0.0.1"):
    """open, closed or filtered. For your own computer only."""
    if host != "127.0.0.1":
        raise ValueError("Scan only your own computer. For others you need written permission.")
    try:
        with socket.create_connection((host, port), timeout=1):
            return "open"
    except ConnectionRefusedError:
        return "closed"
    except TimeoutError:
        return "filtered"

server = socket.create_server(("127.0.0.1", 0))
port = server.getsockname()[1]
print("while the server runs:", state_of(port))
server.close()
print("after it has stopped: ", state_of(port))
```

It prints:

```text
while the server runs: open
after it has stopped:  closed
```

The port did not change. The *program behind it* did. An open port is never a thing by itself. It is always a program that somebody started. So the right question is not "how do I close port 8080?" but "which program is this, and who needs it?" On Linux, `ss -tlnp` tells you.

## Real-life scenario

A developer works on a website for a hotel. To see it on her phone, she starts it so that it listens on `0.0.0.0`. It works. She goes to a café to continue, and leaves it running.

On the café Wi-Fi, her laptop now offers the unfinished website to everybody. It is in **debug mode**, which shows a helpful page with the source code when something goes wrong. In many frameworks, that page can even *run commands*. The database behind it is a copy of the real one, with the real guests.

*What if somebody in the café scans the network out of curiosity?* He finds an open port, sees the website, makes it fail, and gets the debug page. He is now inside her laptop.

*What if she had listened on `127.0.0.1`?* The scan would show nothing. Her phone could not see the site either, and she would have had to use a safer way, such as a private tunnel. In a codespace, forwarded ports are private to you unless you change that. Leave them private.

*What if the database had contained made-up guests?* The attacker would have her laptop, which is bad enough, but not the passports of 3,000 people. **Never use real personal data for development.**

## Common mistakes

- Listening on `0.0.0.0` "to make it work".
- Forgetting `timeout`, so that the scanner waits for ever.
- Sending text where bytes are needed.
- `OSError: Address already in use`: the old program is still running. Stop it with Ctrl+C.
- Thinking that a rule in the web page protects the server.
- Scanning a network that is not yours, "only to learn". Ask first, in writing.

## Check yourself

1. Name the four steps of a server.
2. What is the difference between "closed" and "filtered"?
3. Why can a server never be sure that a browser sent the request?
4. Which part of the code decides who can reach your server?
5. Start `python3 -m http.server 8000 --bind 127.0.0.1` in an empty folder, open it in your browser, and stop it. What did the terminal write, and where have you seen something like it before?

## Sources

Composed from the official Python documentation (`socket`, the Socket Programming HOWTO, `http.server`), Real Python's guide to socket programming, the Nmap documentation on port states, and Flask's documentation on debug mode.
