---
id: c01
title: What MLOps is, and where it fits in an AI product
minutes: 40
---

## In plain words

A model is like a new shop assistant who learned the shop in January. In June the shop sells new products, and the assistant still gives January answers. Nobody notices at first, because the assistant still sounds confident. MLOps is the routine that keeps the assistant useful: write down how they were trained, watch how they answer, and retrain them when the shop changes. The thing to remember: a model starts getting older the day it ships.

## Concept

**MLOps** (machine learning operations) is the set of practices for running models in production as reliably as the rest of your software: training them repeatably, knowing exactly what is deployed, watching how they behave, and updating them safely. It borrows from DevOps (Module 6.4) and adds what is special about models: their behaviour depends on data as much as on code, and the world they were trained for keeps changing.

The lifecycle of a model in production:

1. **Data**: collect, label, check and version the training data.
2. **Train**: run training with recorded parameters, data and code.
3. **Evaluate**: on a fixed test set and on recent data, overall and by slice (Module 5.1).
4. **Register**: store the model with its lineage (which data, which run, which code) and status.
5. **Deploy**: release it like any other change, with a gate and a canary (Module 6.4).
6. **Monitor**: inputs, outputs and, when labels arrive, accuracy.
7. **Retrain**: when the monitoring says the world has moved, go round again.

Most AI products built on large language models still have models of their own: a classifier that routes requests, a reranker, an embedding model fine-tuned for search, a spam filter, a model that predicts which tickets need a human. These are small, cheap and important, and they are exactly the ones that quietly go stale. The same practices also apply, with new names, to prompts and retrieval indexes ("LLMOps"): version them, evaluate them, monitor them, and update them through a gate.

## Deep dive

**Hidden technical debt.** A well-known 2015 paper from Google engineers, *Hidden Technical Debt in Machine Learning Systems* (Sculley and others, NeurIPS 2015), argued that the model code is a small part of a production ML system, surrounded by much larger pieces for data collection, feature extraction, configuration, serving and monitoring, and that ML adds its own kinds of debt: entangled features where changing one input changes everything, hidden feedback loops where the model's outputs shape its future training data, and data dependencies nobody wrote down. MLOps is largely the work of paying that debt down on purpose.

**Maturity levels.** Google Cloud's guide to MLOps describes three levels:

- **Level 0, manual**: notebooks and scripts, a model handed over by email, released rarely, not monitored.
- **Level 1, pipeline automation**: the training pipeline itself is automated and deployed, with data and model validation, triggers for retraining and metadata recorded for every run. The model in production is retrained by the pipeline, not by a person.
- **Level 2, CI/CD for the pipeline**: the pipeline's own components are tested and deployed with CI/CD, so the team can change how models are built quickly and safely.

Most teams do not need level 2 for a small classifier. Almost every team needs to get off level 0: the ticket router in this module's project starts there.

**What to automate first.** In order of value for most teams:

1. Record every training run and register every model with its data fingerprint (lesson 2). Cheap, and it ends "which model is this?".
2. A fixed golden test set and a gate before promotion. It ends "the new model is worse and we shipped it".
3. Monitoring of inputs and, when labels arrive, accuracy (lesson 3). It ends "nobody noticed for six weeks".
4. Automatic retraining on clear triggers (lesson 4). Only once the first three exist, because retraining without them automates mistakes.

**Tools.** Experiment trackers and registries (MLflow is a widely used open-source one), workflow schedulers (Airflow, Prefect, Dagster or a cloud equivalent), data versioning tools, and monitoring tools. They help, but they are not the practice: a team that writes runs to a file and checks drift with a twenty-line script, as you will in the project, is further along than a team with every tool installed and no gate.

## Technical example

Count what a model's history can tell you at each maturity level:

```python
questions = [
    "Which data trained the model now in production?",
    "Which parameters and code produced it?",
    "How did it score on the golden set when it was promoted?",
    "When did its accuracy start falling?",
    "Why was it retrained last week?",
]
answers = {
    "notebook only": [False, False, False, False, False],
    "runs and registry": [True, True, True, False, False],
    "plus monitoring": [True, True, True, True, False],
    "plus a retraining policy with reasons": [True, True, True, True, True],
}
for setup, ok in answers.items():
    print(f"{setup:40} can answer {sum(ok)} of {len(questions)}")
missing = [q for q, ok in zip(questions, answers["runs and registry"]) if not ok]
print("still unanswerable with runs and a registry:", missing)
```

It prints:

```text
notebook only                            can answer 0 of 5
runs and registry                        can answer 3 of 5
plus monitoring                          can answer 4 of 5
plus a retraining policy with reasons    can answer 5 of 5
still unanswerable with runs and a registry: ['When did its accuracy start falling?', 'Why was it retrained last week?']
```

Each step answers questions you will be asked in an incident review. The project builds all four.

## Real-life scenario

An online lender's fraud model was trained once by a data scientist who later left. Two years on, its precision had fallen sharply, because fraud patterns had changed, and nobody knew which data it was trained on, so nobody could tell whether the decline was the model or the data feeding it. Rebuilding took three months: finding the training data, reconstructing the feature code, and setting up a pipeline with tracked runs, a registry, weekly monitoring and a gated monthly retrain. The next shift in fraud patterns was caught in two weeks.

**What if** the original training had been recorded (parameters, data snapshot, code version) and the model registered? The rebuild would have started from a known point instead of archaeology, and the decline would have shown up on a monitoring chart long before it cost money.

## Common mistakes

- Treating a trained model as finished, like a library you install once.
- Automating retraining before you can track runs, gate promotions and monitor.
- Ignoring the small models around an LLM product because "the LLM is the AI".
- Installing tools without deciding the practices they support.
- No owner for the model once its author moves on.

## Check yourself

1. Name the seven stages of a model's lifecycle in production.
2. What distinguishes MLOps level 1 from level 0?
3. Give one example of a hidden feedback loop in an AI product.
4. Your team has a model on level 0. What would you add first, and why?
