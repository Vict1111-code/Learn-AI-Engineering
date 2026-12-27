# Project: A Golden Dataset and Eval Report for a Support Assistant

## The real problem

Kora Home's support assistant has been live for a month. The team "knows" it works because nobody important has complained, and the only number anyone quotes is an average user rating. The head of support wants to change the prompt and try a cheaper model, and asks a fair question: how would we know if either change made things worse? You build the evaluation foundation the team is missing: a month of traces read and understood, a failure taxonomy, a labelling guide that two people agree on, a versioned golden dataset with dev and test splits that cannot leak, and a report that compares the current assistant with a variant fairly.

## What you get

From the project files:

- `make_logs.py` writes `kora_logs/`: 400 traces from the live assistant (question, retrieved documents, answer, channel, language, optional user rating), the 6 few-shot examples currently in its prompt, and the 2 policy changes made during the month. Several failure modes are planted at different rates, and some questions contain customers' names and phone numbers.
- `dataset_check.py` checks your dataset folder: sizes, unique ids, required fields, slices, personal data, near copies between dev and test, leaks from the prompt's examples, manifest hashes and labeller agreement.

## What you build

### Part A: error analysis

- Read at least 100 traces and open-code them (lesson 3). Note the first failure in each.
- Group the notes into a failure taxonomy with counts and an estimated severity; rank the modes.
- `ERROR_ANALYSIS.md`: the taxonomy table, three example traces per top mode, when you reached saturation, and which modes need a code assertion, a model-graded eval or only a fix.

### Part B: the golden dataset

- `GUIDELINES.md`: what correct, partial and wrong mean for this assistant, with examples, and how to label cases affected by the two policy changes.
- Two people (a friend, a classmate, or you a week apart) label the same 50 or more cases; `agreement.json` with both label lists; kappa of 0.6 or more after revising the guide if needed (lesson 2).
- `golden/dev.jsonl` and `golden/test.jsonl` built from the logs (redacted), plus expert-written hard cases and marked synthetic cases where the logs are thin. Slices for topic and language on every case; `depends_on` listing the documents each expected answer relies on. Split by **question family**, so paraphrases never straddle dev and test (lesson 4).
- `golden/MANIFEST.json` with a version and the files' hashes.

### Part C: the comparison

- Two assistant variants answer the test set. With an API key, use a real model and two prompts. Without one, simulate variant B by correcting the answers your taxonomy says the new prompt would fix and breaking a plausible few; say so clearly.
- Grade both with code assertions where possible and by hand for the rest. Report per-slice pass rates with Wilson intervals, the paired counts of fixed and broken cases, the McNemar p-value and a bootstrap interval for the difference (lesson 5), and a switching rule you wrote down before you looked.

### Part D: the report

`REPORT.md`, about two pages: the dataset (sizes, sources, slices, version), the agreement result and what you changed in the guide, the comparison table, your recommendation, and what the dataset still does not cover.

`python dataset_check.py` must show no problems.

## Out of scope

Building a model-graded judge (Module 5.2) and production monitoring (Module 5.4). Note where you would use them.

## Hints

- Read before you count. The rarest planted failure is also one of the most damaging.
- Several traces are near copies of each other and of the prompt's few-shot examples.
- An answer that was right on 5 December may be wrong today. Label against the current policy and say so in the guide.
