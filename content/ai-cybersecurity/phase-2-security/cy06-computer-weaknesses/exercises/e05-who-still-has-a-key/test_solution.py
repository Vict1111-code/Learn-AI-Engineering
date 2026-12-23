import pytest
from solution import review

PASSWD = """\
root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
sync:x:4:65534:sync:/bin:/bin/sync
www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin
nobody:x:65534:65534:nobody:/nonexistent:/usr/sbin/nologin
sani:x:1000:1000:Sani,,,:/home/sani:/bin/bash
ngozi:x:1001:1001:Ngozi Eze,,,:/home/ngozi:/bin/bash
"""
GROUP = "root:x:0:\nsudo:x:27:sani\ndocker:x:999:\nngozi:x:1001:\n"
STATUS = "root L 2027-01-01 0 99999 7 -1\nsani P 2027-01-01 0 99999 7 -1\nngozi P 2027-01-01 0 99999 7 -1\n"
STAFF, ADMINS, GROUPS = {"sani", "ngozi", "bello"}, {"sani"}, {"sudo", "docker"}


def go(passwd="", group="", status="", **more):
    settings = {"staff": STAFF, "admins": ADMINS, "admin_groups": GROUPS, **more}
    return review(PASSWD + passwd, GROUP + group, STATUS + status, **settings)


def test_a_clean_computer():
    assert go() == []


@pytest.mark.parametrize("line, expected", [
    ("helper:x:0:0::/home/helper:/bin/sh", [("second-root", "helper")]),
    ("toor:x:0:0::/root:/usr/sbin/nologin", [("second-root", "toor")]),
    ("mysql:x:114:120:MySQL:/var/lib/mysql:/bin/bash", [("service-login", "mysql")]),
    ("mysql:x:999:120:MySQL:/var/lib/mysql:/bin/false", []),
    ("hostco:x:1002:1002:support:/home/hostco:/bin/bash", [("old-account", "hostco")]),
    ("hostco:x:1002:1002:support:/home/hostco:", [("old-account", "hostco")]),
    ("hostco:x:1002:1002:support:/home/hostco:/usr/bin/zsh", [("old-account", "hostco")]),
    ("hostco:x:1002:1002:support:/home/hostco:/sbin/nologin", []),
    ("bello:x:1003:1003:Mrs. Bello:/home/bello:/bin/bash", []),
])
def test_one_account(line, expected):
    assert go(passwd=line + "\n") == expected


def test_a_locked_password_does_not_close_an_account():
    assert go(passwd="hostco:x:1002:1002::/home/hostco:/bin/bash\n", status="hostco L 2023-02-01 0 99999 7 -1\n") == [("old-account", "hostco")]


def test_no_password():
    assert go(passwd="scan:x:998:998::/:/usr/sbin/nologin\n", status="scan NP 2027-01-01 0 99999 7 -1\n") == [("no-password", "scan")]


def test_members_of_the_groups():
    assert review(PASSWD, "sudo:x:27:sani,ngozi\ndocker:x:999:ngozi\nplugdev:x:46:ngozi\n", STATUS, STAFF, ADMINS, GROUPS) == [("admin-group", "ngozi")]


def test_the_main_group_counts_too():
    passwd = "amina:x:1004:27:Amina,,,:/home/amina:/bin/bash\n"
    assert go(passwd=passwd, staff=STAFF | {"amina"}) == [("admin-group", "amina")]


def test_root_may_be_everywhere():
    assert review(PASSWD, "sudo:x:0:root,sani\n", STATUS, STAFF, ADMINS, GROUPS) == []


def test_several_rules_and_the_order():
    got = go(passwd="web:x:900:999::/srv:/bin/sh\nbackdoor:x:0:27::/:/bin/sh\n\n", status="web NP 2027-01-01 0 99999 7 -1\n\n")
    assert got == [("admin-group", "backdoor"), ("admin-group", "web"), ("no-password", "web"), ("second-root", "backdoor"), ("service-login", "web")]


def test_lists_work_like_sets():
    assert go(staff=list(STAFF), admins=list(ADMINS), admin_groups=list(GROUPS)) == []
