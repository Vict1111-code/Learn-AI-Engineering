import pytest
from solution import borrowed_crown, changeable, open_secrets

FOLDERS = "755 root root d /\n755 root root d /opt\n755 root root d /opt/backup\n755 root root d /usr\n755 root root d /usr/bin\n"
JOB = "/opt/backup/backup.sh"


def with_job(rights="755", owner="root", group="root", folders=FOLDERS):
    return changeable(folders + f"{rights} {owner} {group} f {JOB}\n", [JOB])


def test_all_is_well():
    assert with_job() == []


@pytest.mark.parametrize("rights, owner, group, wrong", [
    ("757", "root", "root", True), ("777", "root", "root", True), ("702", "root", "root", True),
    ("775", "root", "nurses", True), ("775", "root", "root", False), ("755", "root", "nurses", False),
    ("755", "sani", "root", True), ("500", "sani", "sani", True), ("4755", "root", "root", False), ("0755", "root", "root", False),
])
def test_the_file(rights, owner, group, wrong):
    assert with_job(rights, owner, group) == ([JOB] if wrong else [])


@pytest.mark.parametrize("old, new, path", [
    ("755 root root d /opt/backup", "777 root root d /opt/backup", "/opt/backup"),
    ("755 root root d /opt/backup", "1777 root root d /opt/backup", "/opt/backup"),
    ("755 root root d /opt\n", "775 root staff d /opt\n", "/opt"),
    ("755 root root d /\n", "755 hostco root d /\n", "/"),
])
def test_the_folders_above(old, new, path):
    assert with_job(folders=FOLDERS.replace(old, new)) == [path]


def test_several_programs_and_each_place_once():
    listing = FOLDERS.replace("755 root root d /opt/backup", "777 root root d /opt/backup") + f"755 root root f {JOB}\n755 bin root f /opt/backup/b.sh\n755 root root f /usr/bin/tar\n"
    assert changeable(listing, [JOB, "/opt/backup/b.sh", "/usr/bin/tar", JOB]) == ["/opt/backup", "/opt/backup/b.sh"]


def test_what_is_missing_is_a_finding():
    assert changeable(FOLDERS, [JOB]) == [JOB]
    assert changeable("755 root root d /\n", ["/srv/x.sh"]) == ["/srv", "/srv/x.sh"]


def test_places_that_root_does_not_run_are_not_our_business():
    assert changeable(FOLDERS + "777 root root d /srv\n", ["/usr"]) == []


def test_a_path_with_spaces():
    listing = "755 root root d /\n755 root root d /my jobs\n757 root root f /my jobs/run  me.sh\n"
    assert changeable(listing, ["/my jobs/run  me.sh"]) == ["/my jobs/run  me.sh"]


def test_setuid():
    listing = "4755 root root f /usr/bin/passwd\n4755 root root f /opt/tool\n6755 root root f /opt/both\n2755 root mail f /usr/bin/mail\n755 root root f /usr/bin/ls\n4755 sani sani f /home/x\n5755 root root d /srv\n\n"
    assert borrowed_crown(listing, {"/usr/bin/passwd"}) == ["/home/x", "/opt/both", "/opt/tool"]
    assert borrowed_crown(listing, ["/usr/bin/passwd", "/home/x", "/opt/both", "/opt/tool"]) == []


@pytest.mark.parametrize("rights, wrong", [("600", False), ("640", False), ("660", False), ("644", True), ("641", True), ("602", True), ("400", False)])
def test_secrets(rights, wrong):
    assert open_secrets(f"{rights} root booking f /etc/booking/secret.env\n644 root root f /etc/motd\n", ["/etc/booking/secret.env"]) == (["/etc/booking/secret.env"] if wrong else [])


def test_a_secret_that_is_not_in_the_listing():
    assert open_secrets("", ["/b", "/a", "/b"]) == ["/a", "/b"]
