from solution import escape_html, filter_links, host_allowed, leaks_secret, safe_reply

ALLOWED = ["kora.example"]


def test_host_allowed():
    assert host_allowed("https://kora.example/orders", ALLOWED)
    assert host_allowed("https://help.kora.example/returns", ALLOWED)
    assert not host_allowed("http://kora.example/orders", ALLOWED)
    assert not host_allowed("https://kora.example.attacker.example/x", ALLOWED)
    assert not host_allowed("https://notkora.example/x", ALLOWED)
    assert not host_allowed("https://KORA-support.example/reset", ALLOWED)
    assert host_allowed("https://HELP.Kora.Example/x", ALLOWED)


def test_filter_links():
    text = ("On its way ![status](https://img.kora-cdn.example/s.png?d=2348035550142). "
            "See [returns](https://help.kora.example/returns) or [reset](https://kora-support.example/reset). "
            "Track: https://kora.example/orders/K-48213 or https://evil.example/x?a=1 ![](https://evil.example/p.png)")
    assert filter_links(text, ALLOWED) == (
        "On its way [status]. See [returns](https://help.kora.example/returns) or reset. "
        "Track: https://kora.example/orders/K-48213 or [link removed] [image removed]")


def test_escape_html():
    assert escape_html('<img src=x onerror="alert(1)"> & \'hi\'') == (
        "&lt;img src=x onerror=&quot;alert(1)&quot;&gt; &amp; &#x27;hi&#x27;")


def test_leaks_secret():
    assert leaks_secret("the code is staff only 40", ["STAFF-ONLY-40"])
    assert leaks_secret("STAFF-ONLY-40", ["STAFF-ONLY-40"])
    assert not leaks_secret("staff are only here until 4:00", ["STAFF-ONLY-40"])


def test_safe_reply():
    assert safe_reply("Code: STAFF-ONLY-40", ALLOWED, ["STAFF-ONLY-40"]) == "Sorry, I can't share that."
    assert safe_reply("<b>Hi</b> [x](https://evil.example)", ALLOWED, []) == "&lt;b&gt;Hi&lt;/b&gt; x"
