# ACL Milestone 1 — Formula 1 podium prediction

Predict whether a driver finishes on the podium using only information available after qualifying and before the race starts. The dataset is the Ergast Formula 1 World Championship tables, 1950–2024.

## What to open

- `ms1-acl-updated.ipynb` — the run-all notebook: cleaning, the three data-engineering questions, leakage-safe features, models, experiments, and explanations.
- `MILESTONE1_REPORT.pdf` — the written report.

## How to run the notebook

1. Open `ms1-acl-updated.ipynb` on Kaggle.
2. Add the dataset [Formula 1 World Championship (1950–2024)](https://www.kaggle.com/datasets/rohanrao/formula-1-world-championship-1950-2020) as an input.
3. Turn Internet on, then use Run All.

The notebook writes tables and plots under `person1_outputs`.


## ACL Milestone 3 — Member 1: Intent classification and entity extraction

The input preprocessing module classifies F1 questions and extracts the entities
needed for retrieval or podium prediction. It includes a rule-based classifier
and an embedding classifier using `all-MiniLM-L6-v2`.

### Run the intent evaluation

From the repository root, activate your Python environment. The tested versions
are `sentence-transformers==6.3.0`, `torch==2.15.0`, and `scikit-learn==1.6.1`.

```bash
python -m pip install sentence-transformers==6.3.0 torch==2.15.0 scikit-learn==1.6.1
python -m evaluation.evaluate_intents
```

The first embedding run downloads the model from Hugging Face. The evaluation
uses `evaluation/intent_test.csv`, which contains 60 labeled questions across
12 intents. It writes both confusion matrices and the per-question predictions
to `evaluation/`.

| Classifier | Accuracy | Correct |
|---|---:|---:|
| Rule-based | 46.67% | 28/60 |
| Embedding | 63.33% | 38/60 |

The embedding classifier is recommended for chat integration based on this
comparison. The current router still uses the rule-based classifier.

For the methods, confusion matrices, and error analysis, see
[the Member 1 report](ACL_Milestone_3_Member_1_Report.pdf).