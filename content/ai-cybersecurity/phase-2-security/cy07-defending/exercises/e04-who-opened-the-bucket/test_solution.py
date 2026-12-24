from solution import review

AU = "http://acs.amazonaws.com/groups/global/AllUsers"


def ev(i, name, user="tunde", **params):
    return {"eventID": i, "eventName": name, "userIdentity": {"type": "IAMUser", "userName": user}, "requestParameters": params}


def acl(i, bucket, *grantees):
    grants = [{"Grantee": g, "Permission": "READ"} for g in grantees]
    return ev(i, "PutBucketAcl", bucketName=bucket, AccessControlPolicy={"AccessControlList": {"Grant": grants[0] if len(grants) == 1 else grants}})


def policy(i, bucket, principal, effect="Allow"):
    return ev(i, "PutBucketPolicy", bucketName=bucket, bucketPolicy={"Statement": [{"Effect": effect, "Principal": principal, "Action": "s3:GetObject"}]})


def test_the_prescriptions_are_opened():
    assert review([acl("a", "kola-prescriptions", {"URI": AU})]) == [("a", "public_bucket")]


def test_the_website_may_be_public():
    assert review([acl("a", "kola-website-assets", {"URI": AU})]) == []
    assert review([acl("a", "kola-website-assets", {"URI": AU})], public_ok=()) == [("a", "public_bucket")]


def test_a_grant_for_one_account_is_not_public():
    assert review([acl("a", "kola-prescriptions", {"ID": "1234abcd"}), acl("b", "kola-prescriptions", {"ID": "x"}, {"URI": AU})]) == [("b", "public_bucket")]


def test_policies():
    events = [policy("p1", "kola-prescriptions", "*"), policy("p2", "kola-prescriptions", {"AWS": "*"}),
              policy("p3", "kola-prescriptions", {"AWS": "arn:aws:iam::111122223333:root"}), policy("p4", "kola-prescriptions", "*", effect="Deny")]
    assert review(events) == [("p1", "public_bucket"), ("p2", "public_bucket")]


def test_a_single_statement():
    e = ev("p", "PutBucketPolicy", bucketName="kola-prescriptions", bucketPolicy={"Statement": {"Effect": "Allow", "Principal": "*"}})
    assert review([e]) == [("p", "public_bucket")]


def test_keys():
    events = [ev("k1", "CreateAccessKey", user="emeka", userName="emeka"), ev("k2", "CreateAccessKey", user="tunde", userName="backup-svc"),
              ev("k3", "CreateAccessKey", user="ngozi")]
    assert review(events) == [("k2", "key_for_someone_else")]


def test_logins():
    yes = {**ev("l1", "ConsoleLogin"), "additionalEventData": {"MFAUsed": "Yes"}}
    no = {**ev("l2", "ConsoleLogin"), "additionalEventData": {"MFAUsed": "No"}}
    assert review([yes, no, ev("l3", "ConsoleLogin")]) == [("l2", "login_without_mfa")]


def test_the_camera_is_turned_off():
    assert review([ev("s1", "StopLogging"), ev("s2", "DeleteTrail"), ev("s3", "StartLogging")]) == [("s1", "logging_stopped"), ("s2", "logging_stopped")]


def test_strange_events_do_not_stop_the_review():
    strange = [{}, {"eventName": "PutBucketAcl"}, {"eventID": "x", "eventName": "PutBucketAcl", "requestParameters": None},
               {"eventID": "y", "eventName": "PutBucketPolicy", "requestParameters": {"bucketPolicy": "not json"}},
               {"eventID": "z", "eventName": "CreateAccessKey", "userIdentity": None}]
    assert review(strange + [ev("s", "StopLogging")]) == [("s", "logging_stopped")]


def test_order_of_the_events():
    events = [ev("s", "StopLogging"), acl("a", "kola-prescriptions", {"URI": AU}), ev("k", "CreateAccessKey", userName="deploy-svc")]
    assert [i for i, _ in review(events)] == ["s", "a", "k"]
