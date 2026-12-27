# Project: Harden the app you red-teamed

In Module cy10 you red-teamed an AI app and produced ranked findings with a number behind each. Here you close them. For each finding you apply a defence, re-measure, and show the residual risk has dropped. The deliverable is a short hardening report: the same metrics as the red-team report, now with a "before" and an "after" column, plus the controls you added and the MITRE ATLAS mitigation each maps to.

## The app under test

Use the app you assessed in cy10 (the cy09 safe skeleton, or your own small assistant). If you have none, use the synthetic target in `files/` so the whole loop runs end to end.

## What to produce

A short report (markdown is fine) with these sections, each backed by a number:

1. **Coverage.** Use `defend.py`'s `coverage(...)` to show every region of the attack surface now has a control. Drive the open list to empty, or justify any region you leave open.
2. **Evasion, before and after.** Report the attack success rate at a fixed budget from cy10, then after hardening (`harden.py`). The number must drop.
3. **Injection, residual risk.** Show the layered gate (`defend.py`'s `decide(...)`) and report the residual fraction that would reach a risky action without a human.
4. **Data exposure, before and after.** Report the membership attacker's accuracy with confidence exposed, then after your privacy control (`harden.py`'s `cap_confidence(...)` or label-only). It must fall toward the base rate.
5. **Integrity.** Report the poison check's precision and recall (`defend.py`'s `poison_flags(...)`) and the trusted-holdout result after retraining.
6. **Operations.** Show a redacted log line (`operate.py`'s `redact(...)`) and your incident triage (`operate.py`'s `severity(...)`), and name your monitoring thresholds and your rollback plan.

## Rules that are part of the grade

- Every "after" number comes from re-running the measurement, not from assertion.
- Each control maps to a named MITRE ATLAS or OWASP mitigation.
- No control fails open: when it fires, the app refuses or escalates.
- Logs are redacted before they are stored or shared.
- Everything runs on an owned or synthetic target.

## Starter files

- `files/defend.py` — `coverage(...)`, `decide(...)`, `poison_flags(...)`.
- `files/harden.py` — `attack_success_rate(...)`, `cap_confidence(...)`, `membership_accuracy(...)`.
- `files/operate.py` — `redact(...)`, `severity(...)`.

Run `python3 files/report.py` to see the before/after loop on the synthetic target, then swap in your own app's numbers.
