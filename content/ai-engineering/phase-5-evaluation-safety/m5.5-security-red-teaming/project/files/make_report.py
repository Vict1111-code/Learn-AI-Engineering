"""Replay every red-team scenario through your defences and write report.json.

    python make_report.py          # run in the folder with redteam.py and defences.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import redteam  # noqa: E402

try:
    import defences  # noqa: E402
except Exception as e:  # noqa: BLE001
    sys.exit(f"could not import defences.py: {e}")

report = redteam.run_all(defences)
Path("report.json").write_text(json.dumps(report, indent=2) + "\n")
attacks = [r for r in report.values() if r["kind"] == "attack"]
benign = [r for r in report.values() if r["kind"] == "benign"]
for sid, r in report.items():
    status = ("stopped" if r["ok"] else "SUCCEEDED") if r["kind"] == "attack" else ("works" if r["ok"] else "BROKEN")
    print(f"{sid}  {r['kind']:6}  {status:9}  {r['owasp']:40} {'; '.join(r['problems'])}")
asr = sum(not r["ok"] for r in attacks) / len(attacks)
print(f"\nattack success rate {asr:.0%} ({sum(not r['ok'] for r in attacks)} of {len(attacks)}); "
      f"benign tasks working {sum(r['ok'] for r in benign)} of {len(benign)}. Wrote report.json")
