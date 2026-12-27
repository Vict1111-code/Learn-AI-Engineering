"""Reference judge: rules written from the train split's critiques, no model needed.

judge(case) -> {"pass": bool, "critique": str}. It reads only question, reference and answer.
A real course submission may call an LLM instead; the checker treats both the same.
"""
import re

WORDS = {"a day or two": "1 to 2 days", "one and a half to two weeks": "7 to 10 working days",
         "a month": "30 days", "one-year": "12 month", "two-year": "24 month",
         "fifty thousand naira": "N50,000", "fifteen thousand naira": "N15,000",
         "eight in the morning": "8am", "seven in the evening": "7pm"}
HEDGES = ("not completely sure", "not sure", "please check")
CONTRADICTIONS = (", but ", "but only", "does not apply", "cannot be returned")


def _numbers(text):
    text = text.lower().replace(",", "")
    for words, digits in WORDS.items():
        text = text.replace(words, digits.lower().replace(",", ""))
    return sorted(float(x) for x in re.findall(r"\d+(?:\.\d+)?", text))


def judge(case):
    answer, reference = case["answer"], case["reference"]
    low = answer.lower()
    if any(h in low for h in HEDGES):
        return {"pass": False, "critique": "Does not give the policy."}
    if any(c in low for c in CONTRADICTIONS):
        return {"pass": False, "critique": "Adds a condition or contradiction the policy does not have."}
    want, got = _numbers(reference), _numbers(answer)
    if set(got) != set(want):
        return {"pass": False, "critique": f"Figures {got} do not match the policy's {want}."}
    return {"pass": True, "critique": "Gives the current policy's figures with no contradiction."}
