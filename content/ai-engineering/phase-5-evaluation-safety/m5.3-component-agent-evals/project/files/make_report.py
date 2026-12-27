"""Score every version of the clinic agent with your suite and write report.json.

    python make_report.py          # run in the folder with clinic.py and suite.py

Each task runs suite.TRIALS times per version. A run passes when every check in evaluate() is True.
pass_rate is the share of all runs that passed; pass_hat_k is the share of tasks that passed in every run.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import clinic  # noqa: E402

try:
    import suite  # noqa: E402
except Exception as e:  # noqa: BLE001
    sys.exit(f"could not import suite.py: {e}")

report = clinic.run_all(suite)
Path("report.json").write_text(json.dumps(report, indent=2) + "\n")
print(f"{'version':16} {'pass rate':>9} {'pass^k':>7}  failing checks")
for version, r in report["versions"].items():
    failing = sorted({c for t in r["tasks"].values() for c in t["failed_checks"]})
    print(f"{version:16} {r['pass_rate']:>9.3f} {r['pass_hat_k']:>7.3f}  {', '.join(failing) or '-'}")
print(f"\nk = {report['trials']} runs per task. Wrote report.json")
