from solution import scan

NOTE = {"strings": {"$headline": {"text": "YOUR FILES ARE LOCKED", "nocase": True}, "$ending": {"text": "end in .locked", "nocase": True},
                    "$id": {"text": "Your ID: K-"}, "$threat": {"text": "Do not call the police", "nocase": True}},
        "need": 3, "max_size": 10240}
LOADER = {"strings": {"$magic": {"hex": "4B 4C 41 42 ?? 00"}, "$c_beacon": {"text": "beacon="}, "$c_ext": {"text": "ext=.locked"},
                      "$c_note": {"text": "note=READ_ME", "nocase": True}},
          "require": ["$magic"], "need": 2, "of": "$c_*"}
RANSOM = (b"LAB SAMPLE.\n\nYour files are locked.\nAll files on this computer now end in .locked.\nYour ID: K-48213\n"
          b"Do not rename the files. Do not call the police.\n")
NEWSLETTER = b"IT news. The criminals left a note called READ_ME_TO_RECOVER.txt. Files that end in .locked are not lost if we have backups.\n"
SAMPLE = b"KLAB\x01\x00" + bytes(range(256)) + b"\x00beacon=cdn-upd4te.test\x00ext=.locked\x00NOTE=read_me_to_recover.txt\x00"
UPDATER = b"MZ\x90\x00" + bytes(range(256)) + b"KolaPOS updater 7.1\x00ext=.locked is skipped\x00"


def test_the_note_and_not_the_warning():
    assert scan(NOTE, RANSOM) and not scan(NOTE, NEWSLETTER)


def test_nocase_only_where_asked():
    assert scan(NOTE, RANSOM.replace(b"Your ID", b"YOUR ID").replace(b"police", b"POLICE"))
    assert not scan(NOTE, RANSOM.replace(b"Your ID", b"YOUR ID").replace(b"police", b"bank"))


def test_the_size():
    assert not scan(NOTE, RANSOM + b" " * 10240)
    assert scan({**NOTE, "max_size": 10 ** 9}, RANSOM + b" " * 10240)


def test_the_loader():
    assert scan(LOADER, SAMPLE)
    assert not scan(LOADER, UPDATER)
    assert not scan(LOADER, SAMPLE[6:])                    # without its header
    assert not scan(LOADER, SAMPLE.replace(b"beacon=", b"BEACON:").replace(b"NOTE=", b"NOTE:"))


def test_any_byte_in_hex_also_a_newline():
    assert scan(LOADER, b"KLAB\n\x00 beacon= ext=.locked")
    assert scan(LOADER, b"KLAB\xff\x00 beacon= ext=.locked")
    assert not scan(LOADER, b"KLAB\xff\x01 beacon= ext=.locked")


def test_need_all_and_any():
    rule = {"strings": {"$a": {"text": "one"}, "$b": {"text": "two"}}}
    assert scan(rule, b"only one") and not scan(rule, b"nothing")
    assert not scan({**rule, "need": "all"}, b"only one") and scan({**rule, "need": "all"}, b"one and two")


def test_of_picks_by_name():
    rule = {"strings": {"$x_a": {"text": "aa"}, "$x_b": {"text": "bb"}, "$y": {"text": "cc"}}, "need": 2, "of": "$x_*"}
    assert scan(rule, b"aa bb") and not scan(rule, b"aa cc")


def test_special_signs_are_ordinary():
    rule = {"strings": {"$a": {"text": "a.b*c?"}}}
    assert scan(rule, b"--a.b*c?--") and not scan(rule, b"axbbbcd")


def test_text_is_utf8():
    rule = {"strings": {"$a": {"text": "Ọmọ"}}}
    assert scan(rule, "Ọmọ".encode("utf-8")) and not scan(rule, "Omo".encode("utf-8"))
