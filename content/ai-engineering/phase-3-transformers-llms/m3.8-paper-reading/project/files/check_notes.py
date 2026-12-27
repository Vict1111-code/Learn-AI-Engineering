"""Checks the form of your seven paper summaries. It cannot judge whether they are right: that is the audit's job.

Usage:  python check_notes.py [notes folder]      (default: notes)

Each summary is one Markdown file in the folder, with:
  - a first line "# <title of the paper>"
  - the arXiv link of each paper it covers, for example https://arxiv.org/abs/1706.03762
  - the sections "## Problem", "## Idea", "## Evidence" and "## Limitation", in this order, none empty
  - at least one number in "## Evidence", with what it measures
  - between 150 and 450 words in total
  - quotations (text in "double quotes") of at most 15 words each
"""
import re
import sys
from pathlib import Path

PAPERS = {
    "1706.03762": "Attention Is All You Need",
    "2005.14165": "Language Models are Few-Shot Learners",
    "2001.08361": "Scaling Laws for Neural Language Models",
    "2203.15556": "Training Compute-Optimal Large Language Models",
    "2203.02155": "Training language models to follow instructions with human feedback",
    "2305.18290": "Direct Preference Optimization",
    "2201.11903": "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models",
    "2309.06180": "Efficient Memory Management for Large Language Model Serving with PagedAttention",
}
TOGETHER = {"2001.08361", "2203.15556"}  # the two scaling papers share one summary
SECTIONS = ["Problem", "Idea", "Evidence", "Limitation"]


def check_file(path):
    text = path.read_text(encoding="utf-8")
    problems = []
    lines = text.splitlines()
    if not lines or not lines[0].startswith("# "):
        problems.append("the first line must be '# <title of the paper>'")
    ids = set(re.findall(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{5})", text))
    if not ids & set(PAPERS):
        problems.append("no arXiv link to one of the seven papers")
    found = [m.group(1).strip() for m in re.finditer(r"^## (.+)$", text, re.M)]
    order = [s for s in found if s in SECTIONS]
    if order != SECTIONS:
        problems.append(f"sections must be {', '.join('## ' + s for s in SECTIONS)} in this order; found {order or 'none'}")
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    body = {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}
    for s in SECTIONS:
        if s in body and len(body[s].split()) < 10:
            problems.append(f"'## {s}' has fewer than 10 words")
    if "Evidence" in body and not re.search(r"\d", body["Evidence"]):
        problems.append("'## Evidence' has no number")
    words = len(re.sub(r"https?://\S+", "", text).split())
    if not 150 <= words <= 450:
        problems.append(f"{words} words; write between 150 and 450")
    for q in re.findall(r'"([^"]+)"', text):
        if len(q.split()) > 15:
            problems.append(f"a quotation of {len(q.split())} words; quote at most 15, and say the rest in your own words")
    return ids & set(PAPERS), problems


def main(folder):
    files = sorted(p for p in Path(folder).glob("*.md") if p.name.lower() != "readme.md")
    if not files:
        print(f"FAIL no summaries found in {folder}/")
        return 1
    covered, bad = set(), 0
    for f in files:
        ids, problems = check_file(f)
        covered |= ids
        if len(ids) > 1 and ids != TOGETHER:
            problems.append("one paper per summary; only the two scaling papers share one, with both links")
        print(("ok  " if not problems else "FAIL") + f" {f.name}" + "".join(f"\n       - {p}" for p in problems))
        bad += bool(problems)
    missing = [f"{PAPERS[i]} ({i})" for i in PAPERS if i not in covered]
    if missing:
        print("FAIL papers without a summary:\n       - " + "\n       - ".join(missing))
    if len(files) != 7:
        print(f"FAIL {len(files)} summaries; there should be 7 (the two scaling papers share one)")
    ok = not bad and not missing and len(files) == 7
    print("\nAll seven summaries have the right form." if ok else "\nFix the points above, then run the check again.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "notes"))
