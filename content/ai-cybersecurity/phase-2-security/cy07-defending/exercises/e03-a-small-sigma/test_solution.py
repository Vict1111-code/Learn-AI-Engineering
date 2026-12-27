import pytest
from solution import matches

SHADOWS = {"selection": {"Image|endswith": "\\vssadmin.exe", "CommandLine|contains|all": ["delete", "shadows"]},
           "condition": "selection"}
ATTACK = {"Image": "C:\\Windows\\System32\\VSSADMIN.EXE", "CommandLine": "vssadmin.exe Delete Shadows /all /quiet", "User": "KOLA\\tunde"}
BACKUP = {"Image": "C:\\Windows\\System32\\vssadmin.exe", "CommandLine": "vssadmin.exe list shadows", "User": "KOLA\\SYSTEM"}


def test_the_attack_and_not_the_backup():
    assert matches(SHADOWS, ATTACK) and not matches(SHADOWS, BACKUP)


def test_a_filter():
    rule = {"selection": {"Image|endswith": "\\vssadmin.exe"}, "filter": {"User": "kola\\system"}, "condition": "selection and not filter"}
    assert matches(rule, ATTACK) and not matches(rule, BACKUP)


def test_a_list_of_values_is_or():
    rule = {"selection": {"eventName": ["PutBucketAcl", "PutBucketPolicy"]}, "condition": "selection"}
    assert matches(rule, {"eventName": "PutBucketPolicy"}) and not matches(rule, {"eventName": "GetObject"})


def test_a_list_of_mappings_is_or():
    rule = {"selection": [{"tool": "export_customers", "user_role": "customer"}, {"tool": "send_email", "args.to_self": False}],
            "condition": "selection"}
    assert matches(rule, {"tool": "send_email", "user_role": "customer", "args": {"to_self": False}})
    assert matches(rule, {"tool": "export_customers", "user_role": "customer"})
    assert not matches(rule, {"tool": "export_customers", "user_role": "staff"})
    assert not matches(rule, {"tool": "send_email", "user_role": "customer", "args": {"to_self": True}})


def test_nested_fields_and_missing_ones():
    rule = {"selection": {"requestParameters.bucketName": "kola-prescriptions", "userIdentity.principalId": "ANONYMOUS_PRINCIPAL"},
            "condition": "selection"}
    read = {"requestParameters": {"bucketName": "kola-prescriptions"}, "userIdentity": {"principalId": "ANONYMOUS_PRINCIPAL"}}
    assert matches(rule, read)
    assert not matches(rule, {"requestParameters": {"bucketName": "kola-prescriptions"}, "userIdentity": {"type": "IAMUser"}})
    assert not matches(rule, {"requestParameters": "kola-prescriptions"})


def test_null_means_missing():
    rule = {"selection": {"eventName": "ConsoleLogin", "additionalEventData.MFAUsed": None}, "condition": "selection"}
    assert matches(rule, {"eventName": "ConsoleLogin"})
    assert not matches(rule, {"eventName": "ConsoleLogin", "additionalEventData": {"MFAUsed": "Yes"}})


def test_wildcards_and_whole_values():
    rule = {"selection": {"cs-uri-stem": ["/.env", "/.git/*"]}, "condition": "selection"}
    assert matches(rule, {"cs-uri-stem": "/.git/config"}) and matches(rule, {"cs-uri-stem": "/.ENV"})
    assert not matches(rule, {"cs-uri-stem": "/help/.env-example"})
    one = {"selection": {"User": "kola\\?unde"}, "condition": "selection"}
    assert matches(one, {"User": "KOLA\\tunde"}) and not matches(one, {"User": "KOLA\\ttunde"})


def test_startswith_and_numbers():
    rule = {"selection": {"c-ip|startswith": "198.51.100.", "sc-status": 500}, "condition": "selection"}
    assert matches(rule, {"c-ip": "198.51.100.48", "sc-status": 500})
    assert not matches(rule, {"c-ip": "198.51.100.48", "sc-status": 200})
    assert not matches(rule, {"c-ip": "10.198.51.100", "sc-status": 500})


def test_one_of_and_all_of():
    det = {"selection_temp": {"Image|contains": "\\AppData\\Local\\Temp\\"}, "selection_task": {"Image|endswith": "\\schtasks.exe"},
           "condition": "1 of selection_*"}
    temp = {"Image": "C:\\Users\\tunde\\AppData\\Local\\Temp\\winupd.exe"}
    assert matches(det, temp) and matches(det, {"Image": "C:\\Windows\\System32\\schtasks.exe"})
    assert not matches(det, {"Image": "C:\\Windows\\notepad.exe"})
    assert not matches({**det, "condition": "all of selection_*"}, temp)
    assert matches({**det, "condition": "1 of them"}, temp)


def test_brackets_and_strength():
    det = {"a": {"x": 1}, "b": {"y": 1}, "c": {"z": 1}}
    assert matches({**det, "condition": "a or b and c"}, {"x": 1})
    assert not matches({**det, "condition": "(a or b) and c"}, {"x": 1})
    assert matches({**det, "condition": "not a and not b"}, {"z": 1})
    assert not matches({**det, "condition": "not (a or c)"}, {"z": 1})


def test_a_condition_cannot_run_code():
    with pytest.raises(Exception):
        matches({"selection": {"x": 1}, "condition": "selection or __import__('os').getcwd()"}, {"x": 2})
