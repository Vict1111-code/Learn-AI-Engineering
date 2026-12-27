// Exercises that need PyTorch cannot run in the browser. The learner downloads one check file, runs it beside
// solution.py and pastes the RESULT line. The code in that line ties the result to exactly this solution and these tests.
// It prevents mix-ups, not cheating: results are self-reported, like the ones from the browser playground.

export const checkFileName = (exId: string) => `check_${exId.split("-")[0]}.py`;

/** Must match `clean` in the Python template. */
const clean = (s: string) => s.replace(/\r\n?/g, "\n").replace(/[ \t\n]+$/, "");

export async function resultCode(solution: string, tests: string, passed: number, total: number): Promise<string> {
  const bytes = new TextEncoder().encode(`${clean(solution)}\n#\n${clean(tests)}\n#\n${passed}/${total}`);
  const hash = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(hash)].map((b) => b.toString(16).padStart(2, "0")).join("").slice(0, 12);
}

export type LocalResult = { passed: number; total: number } | { error: string };

export async function readResult(line: string, solution: string, tests: string): Promise<LocalResult> {
  const m = line.match(/RESULT\s+(\d+)\/(\d+)\s+([0-9a-f]{12})/);
  if (!m) return { error: "Paste the whole line that starts with RESULT, for example: RESULT 13/13 0a1b2c3d4e5f" };
  const passed = Number(m[1]), total = Number(m[2]);
  if (total === 0 || passed > total) return { error: "This result has no tests in it. Look at the messages above the RESULT line." };
  if (await resultCode(solution, tests, passed, total) !== m[3])
    return { error: "This result belongs to different code. Paste the same solution.py that you tested, or run the check again." };
  return { passed, total };
}

/** The packages the tests need. Hugging Face exercises also need transformers. */
export const pipInstall = (tests: string) =>
  `pip install torch${/^(import|from) transformers/m.test(tests) ? " transformers" : ""} numpy pytest`;

export function checkFile(exId: string, tests: string): string {
  // JSON strings are valid Python string literals once characters outside ASCII are escaped.
  const literal = JSON.stringify(clean(tests)).replace(/[\u007f-\uffff]/g, (c) => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0"));
  return `"""Checks your solution.py for exercise ${exId}. Keep both files in the same folder and run:

    ${pipInstall(tests)}
    python ${checkFileName(exId)}

Then copy the last line, which starts with RESULT, into the exercise page.
"""
import hashlib
import sys
import tempfile
from pathlib import Path

import pytest

TESTS = ${literal}


def clean(text):
    return text.replace("\\r\\n", "\\n").replace("\\r", "\\n").rstrip(" \\t\\n")


class Count:
    def __init__(self):
        self.failed, self.names = set(), set()

    def pytest_runtest_logreport(self, report):
        self.names.add(report.nodeid)
        if not report.passed:
            self.failed.add(report.nodeid)

    def pytest_collectreport(self, report):
        if report.failed:
            self.names.add(report.nodeid)
            self.failed.add(report.nodeid)


here = Path(__file__).resolve().parent
solution = here / "solution.py"
if not solution.exists():
    sys.exit(f"solution.py was not found in {here}")
sys.path.insert(0, str(here))
sys.dont_write_bytecode = True
count = Count()
with tempfile.TemporaryDirectory() as tmp:
    test = Path(tmp) / "test_solution.py"
    test.write_text(TESTS, encoding="utf-8")
    pytest.main(["-q", "--tb=short", "-p", "no:cacheprovider", "--rootdir", tmp, str(test)], plugins=[count])
total, passed = len(count.names), len(count.names) - len(count.failed)
text = f"{clean(solution.read_text(encoding='utf-8'))}\\n#\\n{clean(TESTS)}\\n#\\n{passed}/{total}"
print(f"\\nRESULT {passed}/{total} {hashlib.sha256(text.encode()).hexdigest()[:12]}")
`;
}
