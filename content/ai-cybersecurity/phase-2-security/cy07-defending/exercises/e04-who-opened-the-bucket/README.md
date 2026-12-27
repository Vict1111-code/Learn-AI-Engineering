# E04. Who opened the bucket?

**Scenario.** Kola keeps prescriptions in cloud storage, in a "bucket" called `kola-prescriptions`. The cloud writes
every change into a log called CloudTrail. In most attacks on the cloud, nothing is broken: somebody signs in with a
real password and changes a setting. So the defender's question is not "which line is strange?" but "which change
breaks one of our rules?" Mrs. Adeyemi, the owner, has four rules, and you turn them into code.

**Task.** Write `review(events, public_ok=("kola-website-assets",))`. `events` is a list of CloudTrail events
(dictionaries, as in `cloud.jsonl`). Return a list of `(eventID, kind)` in the order of the events:

1. `"public_bucket"`: a bucket is opened to everybody, and it is not in `public_ok`. That is a `PutBucketAcl` with a
   grant whose `Grantee` has the `URI` `http://acs.amazonaws.com/groups/global/AllUsers`, or a `PutBucketPolicy` whose
   policy has a statement with `"Effect": "Allow"` and a `Principal` of `"*"` or `{"AWS": "*"}`.
2. `"key_for_someone_else"`: `CreateAccessKey` where `requestParameters.userName` is not the person who did it
   (`userIdentity.userName`). A person who makes a key for *themselves* is normal.
3. `"login_without_mfa"`: a `ConsoleLogin` with `additionalEventData.MFAUsed` equal to `"No"`.
4. `"logging_stopped"`: `StopLogging` or `DeleteTrail`. An attacker who turns off the camera is telling you something.

Fields can be missing in any event, and `Grant` can be one grant or a list of them. Nothing may raise an error.

**Hints.** Write a small `get(event, "requestParameters.bucketName")` that walks into the dictionaries and gives
`None` when a step is missing. For the policy, look at every statement; `Statement` can also be a single dictionary.

**What if** every `PutBucketAcl` were an alarm? The marketing team changes the website bucket every week. After ten
false alarms, nobody looks, and the eleventh is the prescriptions.

**What if** you only checked `CreateAccessKey` at all? Staff make keys for themselves every day. The one that matters
is a key for a service account, because it stays valid after the stolen password is changed. Sigma cannot compare two
fields of one event. Python can, and this is one reason why a hunt is written in a program.

**This is a piece of the project.** These are four of your findings, and you will write two of them as Sigma rules.
