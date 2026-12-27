import copy
import json
from pathlib import Path

import pytest
from audit import audit, main, older

HERE = Path(__file__).resolve().parent
SERVER = (HERE / "server.txt").read_text(encoding="utf-8")
RULES = json.loads((HERE / "rules.json").read_text(encoding="utf-8"))
ADVISORIES = json.loads((HERE / "advisories.json").read_text(encoding="utf-8"))


def found(old="", new="", rules=RULES):
    assert old in SERVER
    return {(f["rule"], f["thing"]) for f in audit(SERVER.replace(old, new, 1) if old else SERVER, copy.deepcopy(rules), ADVISORIES)}


def test_an_old_package_and_a_backported_one():
    assert ("old-software", "apache2") in found() and ("old-software", "openssh-server") not in found()


def test_a_number_with_two_digits():
    assert older("3ubuntu13.4", "3ubuntu13.13") and not older("3ubuntu13.13", "3ubuntu13.4")


def test_the_earliest_date_of_two_advisories():
    assert {"rule": "old-software", "thing": "openssl", "due": "2027-01-19"} in audit(SERVER, RULES, ADVISORIES)


def test_a_door_for_the_computer_itself_is_fine():
    assert ("open-service", "5432/tcp") not in found()
    assert ("open-service", "5432/tcp") in found("127.0.0.1:5432", "0.0.0.0:5432")


def test_the_first_ssh_value_wins():
    assert ("ssh-setting", "passwordauthentication (everybody)") in found()
    assert ("ssh-setting", "passwordauthentication (everybody)") not in found("PasswordAuthentication yes", "PasswordAuthentication no")


def test_an_exception_for_one_person():
    assert ("ssh-setting", "passwordauthentication (User hostco)") in found()


def test_a_second_administrator():
    assert ("second-root", "systemd-help") in found()


def test_the_main_group_makes_an_administrator():
    assert ("admin-group", "amina") in found("amina:x:1004:1004", "amina:x:1004:27")


def test_the_folder_above_the_script():
    assert {("root-runs", "/opt"), ("root-runs", "/opt/backup")} <= found() and ("root-runs", "/opt/backup/backup.sh") not in found()


def test_a_rule_without_arguments():
    assert ("sudo-rule", "chuka: /usr/bin/systemctl") in found()
    assert ("sudo-rule", "chuka: /usr/bin/systemctl") not in found("NOPASSWD: /usr/bin/systemctl", "/usr/bin/systemctl restart booking.service")


def test_a_backup_that_stopped_in_november():
    assert ("backup", "photos: no good copy") in found()


@pytest.mark.parametrize("part", ["=== files ===", "=== sudoers ==="])
def test_a_missing_part_is_an_error(part):
    with pytest.raises(ValueError, match="not complete"):
        found(part, "=== something else ===")


def test_the_repaired_server_has_one_finding():
    repaired = (HERE / "repaired.txt").read_text(encoding="utf-8")
    assert [f["thing"] for f in audit(repaired, RULES, ADVISORIES)] == ["rayview"]


def test_the_exit_codes(capsys):
    assert main([str(HERE / f) for f in ("server.txt", "rules.json", "advisories.json")]) == 1
    assert "29 findings" in capsys.readouterr().out
    assert main(["nothing.txt", "x", "y"]) == 2 and "could not check" in capsys.readouterr().err
