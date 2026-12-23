import pytest
from solution import differences, read

TEXT = """\
# from sshd_config.d/50-cloud-init.conf
PasswordAuthentication yes
# from sshd_config
Port 22
PermitRootLogin no

PasswordAuthentication no
Match User backup
    PasswordAuthentication yes
    X11Forwarding no
"""
WANTED = {"passwordauthentication": "no", "permitrootlogin": "no"}
DEFAULTS = {"passwordauthentication": "yes", "permitrootlogin": "prohibit-password", "x11forwarding": "no"}


def test_the_example():
    settings, exceptions = read(TEXT)
    assert settings == {"passwordauthentication": "yes", "port": "22", "permitrootlogin": "no"}
    assert exceptions == [("User backup", "passwordauthentication", "yes"), ("User backup", "x11forwarding", "no")]
    assert differences(TEXT, WANTED, DEFAULTS) == [("User backup", "passwordauthentication", "yes"), ("everybody", "passwordauthentication", "yes")]


def test_the_first_value_wins():
    assert read("A 1\nA 2\na 3")[0] == {"a": "1"}


def test_keywords_in_any_letters_but_values_as_they_are():
    assert read("PERMITROOTLOGIN No")[0] == {"permitrootlogin": "No"}
    assert differences("PERMITROOTLOGIN no\npasswordAuthentication no", WANTED, DEFAULTS) == []


@pytest.mark.parametrize("line", ["PermitRootLogin no # since 2027", "   PermitRootLogin   no  ", "PermitRootLogin\tno", "PermitRootLogin no   #x"])
def test_spaces_and_comments(line):
    assert read(line)[0] == {"permitrootlogin": "no"}


def test_a_commented_setting_does_not_count():
    assert read("#PermitRootLogin no\n  # PermitRootLogin no")[0] == {}


def test_values_with_several_words():
    assert read("AllowUsers sani chuka")[0] == {"allowusers": "sani chuka"}


def test_what_is_missing_has_the_default():
    assert differences("", WANTED, DEFAULTS) == [("everybody", "passwordauthentication", "yes"), ("everybody", "permitrootlogin", "prohibit-password")]
    assert differences("", {"x11forwarding": "no"}, DEFAULTS) == []


def test_an_exception_is_reported_only_if_it_differs():
    text = "PasswordAuthentication no\nPermitRootLogin no\nMatch Address 10.0.0.0/8\nPermitRootLogin no\nPasswordAuthentication yes"
    assert differences(text, WANTED, DEFAULTS) == [("Address 10.0.0.0/8", "passwordauthentication", "yes")]


def test_match_all_ends_the_block():
    text = "Match User a\nX 1\nMatch all\nPermitRootLogin yes\nmatch ALL\nY 2"
    assert read(text) == ({"permitrootlogin": "yes", "y": "2"}, [("User a", "x", "1")])


def test_two_blocks_and_repeated_settings():
    text = "Match User a\nX 1\nX 2\nMatch User b\nX 3\nMatch User a\nX 4\nZ 5"
    assert read(text)[1] == [("User a", "x", "1"), ("User b", "x", "3"), ("User a", "z", "5")]


def test_a_setting_in_a_block_does_not_change_everybody():
    text = "Match User a\nPermitRootLogin no\nPasswordAuthentication no"
    assert [d[0] for d in differences(text, WANTED, DEFAULTS)] == ["everybody", "everybody"]


def test_other_settings_are_not_our_business():
    assert differences(TEXT, {"permitrootlogin": "no"}, DEFAULTS) == []
