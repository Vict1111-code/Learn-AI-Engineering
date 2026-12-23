---
id: c06
title: What happens when you open a website
minutes: 50
---

## Concept

You type `https://clinic.example` and press Enter. Less than a second later there is a page. In between, four conversations happen, always in this order:

1. **DNS**: "What is the address of clinic.example?"
2. **TCP**: "Can we talk?"
3. **TLS**: "Prove who you are, and let us agree on a secret."
4. **HTTP**: "Please give me the page."

It is like visiting an office for the first time. You look up the address (DNS). You knock and someone opens (TCP). You check their identity card and go into a private room (TLS). Then you ask for what you came for (HTTP).

This lesson matters more than any other in the module. Nearly everything you will attack or defend later happens in one of these four steps. When something goes wrong, the first question is always: *which step?*

## Deep dive

**Step 1. DNS: from a name to an address.** Computers deliver to numbers and people remember names. DNS translates. Your browser first checks whether it already knows the answer. If not, it asks a **resolver**, usually run by your internet provider. If the resolver does not know either, it asks three kinds of server in turn:

- A **root** server: "I do not know clinic.example, but these servers look after `.example`."
- The **TLD** server: "I do not know the address, but this server is responsible for clinic.example."
- The **authoritative** server: "It is 203.0.113.80."

The resolver gives you the answer and remembers it for a while. That time is set by the owner and is called the **TTL**. This is why a change to a website's address can take hours to reach everyone.

*Security view:* classic DNS is not encrypted, so your provider can see which names you look up. And whoever controls the answer controls where you go.

**Step 2. TCP: open the connection.** Your browser connects to `203.0.113.80` on port 443 with the three-way handshake from the last lesson.

**Step 3. TLS: identity and secrecy.** Three things happen, and in TLS 1.3 they take only one round trip:

- Both sides agree on which encryption to use.
- The server shows a **certificate**. It says "the holder of this key controls the name clinic.example", and it is signed by an organisation your browser already trusts. The browser checks the signature, the name and the dates.
- Both sides create the same secret key without ever sending it. Everything after this is encrypted with it.

Now be exact about what the padlock means. It means that nobody *on the way* can read or change what you send, and that you are talking to whoever controls that name. It does **not** mean they are honest. A thief who registers `my-bank-login.example` can get a perfectly valid certificate for it in minutes.

And it does not hide everything. The network can still see which address you connect to, how much you send and when. The site's name is usually visible as well, because the browser mentions it at the start of the handshake.

**Step 4. HTTP: ask for the page.** The request is plain text inside the encrypted connection:

```text
GET /appointments HTTP/1.1
Host: clinic.example
```

The answer starts with a **status code**. Its first digit tells the story: `2xx` it worked, `3xx` go somewhere else, `4xx` you made a mistake (`404` not found, `403` not allowed), `5xx` the server failed.

The page then asks for more: images, styles, scripts. Each is another request. One page often makes more than 50.

**HTTP has no memory.** Every request is independent. The server does not know that you are the person who logged in one second ago. So after you log in, it gives your browser a **cookie**: a long random value to show each time. The cookie *is* your identity from then on. Anyone who steals it is logged in as you, without your password. Remember this for Module 5.

## Technical example

`curl -v` shows all four steps. This is saved output, shortened. Lines with `>` are what you sent, and lines with `<` are what came back.

```bash
cat > pageload.txt <<'C'
* Host clinic.example:443 was resolved.
* IPv4: 203.0.113.80
* Trying 203.0.113.80:443...
* Connected to clinic.example (203.0.113.80) port 443
* SSL connection using TLSv1.3 / TLS_AES_256_GCM_SHA384
* Server certificate:
*  subject: CN=clinic.example
*  expire date: Mar 14 23:59:59 2027 GMT
> GET /appointments HTTP/1.1
> Host: clinic.example
< HTTP/1.1 200 OK
< Content-Type: text/html
< Set-Cookie: session=8f3b91; Secure; HttpOnly
C
grep 'IPv4' pageload.txt | cut -d' ' -f3
grep -oE 'TLSv[0-9.]+' pageload.txt
grep '^< HTTP' pageload.txt | cut -d' ' -f3
```

It prints:

```text
203.0.113.80
TLSv1.3
200
```

DNS gave the address, TLS 1.3 protects the connection, and the server answered 200. You just read a page load from evidence.

Do it for real: in any browser press **F12**, choose **Network**, and reload a page. Click the first line and find the address, the status and the cookies.

## Real-life scenario

"The hospital website is down!" The receptionist is shouting. Four different faults can look the same to her. You go through the steps:

- **DNS fails**: "server not found". Perhaps nobody renewed the domain name.
- **TCP fails**: "took too long to respond". The server is off, or a firewall is blocking it.
- **TLS fails**: "your connection is not private". The certificate expired last night.
- **HTTP fails**: a page appears, but it says `500`. The server is running and its program is broken.

Each has a different fix and a different person to phone. Someone who knows the four steps finds the right one in a minute. Someone who does not will restart the router all morning.

*What if the staff click through the certificate warning because "it always says that"?* One day the warning will be real: someone on the café Wi-Fi is pretending to be the site. People who are trained to ignore the warning will hand over their passwords. That is why an expired certificate is a security problem and not only an annoyance.

*What if a fraud message links to `https://my-bank-secure.example` and it has a padlock?* The connection really is encrypted, straight to the thief. Check the **name**, not the padlock.

*What if someone changes your router's DNS setting?* You type the right name and are sent to the wrong address. TLS now saves you, because the fake site cannot show a valid certificate for the real name. Unless you click through the warning.

## Common mistakes

- "The padlock means the site is safe." It means the connection is private.
- "HTTPS hides which site I visit." The address, and usually the name, are visible to your network.
- "404 means the site is down." The site answered. That page is missing.
- Treating a cookie as harmless. A session cookie is as good as a password until it expires.

## Check yourself

1. Name the four steps in order, with the question that each one asks.
2. A certificate is valid. What has been proved, and what has not?
3. Why can a stolen cookie be as dangerous as a stolen password?
4. A user sees "server not found" and another sees "500". Which step failed for each?
5. Explain a page load to someone who has never studied computers, in eight sentences. Record yourself. You will write this down for the project.

## Sources

Composed from MDN's *Overview of HTTP*, Cloudflare's Learning Center (DNS server types, TLS handshake) and its engineering article on TLS 1.3, and RFC 8446 (TLS 1.3).
