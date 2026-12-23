import pytest
from solution import review

RESTART = "/usr/bin/systemctl restart booking.service"
AGREED = {"chuka": [RESTART], "%sudo": ["ALL"], "root": ["ALL"]}


def test_only_agreed_rules():
    text = f"# people\nDefaults  env_reset\nDefaults:chuka !requiretty\n\nroot ALL=(ALL:ALL) ALL\n%sudo   ALL=(ALL:ALL) ALL\nchuka ALL=(root) {RESTART}\n"
    assert review(text, AGREED) == []


@pytest.mark.parametrize("command, why", [
    ("ALL", "everything"), ("/usr/bin/systemctl", "any arguments"), ("/opt/tools/*", "pattern"), ("/usr/bin/tail /var/log/?", "pattern"), ("/bin/x [ab]", "pattern"),
    ("systemctl restart booking.service", "no full path"), ("!/usr/bin/passwd", "exception"), ("!/usr/bin/*", "exception"),
    ("/usr/bin/systemctl stop booking.service", "not agreed"), (RESTART + " --now", "not agreed"), ("/usr/bin/vim /etc/hosts", "not agreed"),
])
def test_the_reasons(command, why):
    assert review(f"chuka ALL=(root) {command}", AGREED) == [("chuka", command, why)]


def test_agreed_for_one_is_not_agreed_for_another():
    assert review(f"amina ALL=(root) {RESTART}\namina ALL=(ALL) ALL", AGREED) == [("amina", RESTART, "not agreed"), ("amina", "ALL", "everything")]


@pytest.mark.parametrize("line", [
    f"chuka ALL=(root) NOPASSWD: {RESTART}", f"chuka ALL=(root) NOPASSWD:{RESTART}", f"chuka ALL={RESTART}", f"chuka ALL = (root:root)   NOPASSWD: SETENV:  {RESTART}",
    f"chuka\tserver1=(root) {RESTART.replace(' ', '   ')}  ", f"chuka ALL=(root){RESTART}",
])
def test_other_ways_to_write_the_same(line):
    assert review(line, AGREED) == []


def test_several_commands():
    text = f"chuka ALL=(root) {RESTART}, NOPASSWD: /usr/bin/less, ALL , !/usr/bin/su"
    assert review(text, AGREED) == [("chuka", "!/usr/bin/su", "exception"), ("chuka", "/usr/bin/less", "any arguments"), ("chuka", "ALL", "everything")]


def test_a_command_with_an_equal_sign():
    assert review("chuka ALL=(root) /usr/bin/set level=3", AGREED) == [("chuka", "/usr/bin/set level=3", "not agreed")]
    assert review("chuka ALL=(root) /usr/bin/set level=3", {"chuka": ["/usr/bin/set level=3"]}) == []


def test_once_and_sorted():
    text = "zed ALL=(ALL) ALL\namina ALL=(ALL) ALL\nzed ALL=(root) NOPASSWD: ALL"
    assert review(text, AGREED) == [("amina", "ALL", "everything"), ("zed", "ALL", "everything")]


def test_a_group_is_not_a_person():
    assert review("sudo ALL=(ALL) ALL", AGREED) == [("sudo", "ALL", "everything")]
