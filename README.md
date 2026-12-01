# Capstone Project - Release the Assistant

Bosch AI Testing Academy. Individual work, 3.5 hours, marked out of 100.

You have inherited the **Nordvale Warranty Claims Assistant**, a retrieval
augmented chatbot answering customer questions from four warranty policy
documents. The business wants to ship it. Nobody has told you what is wrong
with it.

Your job: build an evaluation, run it, read what the metrics tell you, and
give the product owner a release recommendation they can defend.

Read the learner brief for the full task descriptions and the marking scheme.
This file is just how to get running.

---

## Setup

Do this first. Budget 15 minutes. If anything below fails, raise your hand
straight away - you lose no marks for setup problems, but you lose time.

**1. Virtual environment**

```
cd warranty-capstone
python -m venv .venv
```

Windows: `.venv\Scripts\activate`
Linux or macOS: `source .venv/bin/activate`

**2. Dependencies**

```
pip install -r requirements.txt
```

Two to three minutes.

**3. Your Azure settings**

Copy `.env.example` to `.env`, then fill in the values from your instructor's
card:

| Setting | What it is |
| --- | --- |
| `AZURE_OPENAI_ENDPOINT` | Your endpoint URL, ending in a forward slash |
| `AZURE_OPENAI_API_KEY` | Your key |
| `AZURE_OPENAI_API_VERSION` | Leave as supplied |
| `AZURE_CHAT_DEPLOYMENT` | **Your own** chat deployment name |
| `AZURE_CHAT_MODEL_NAME` | The base model that deployment runs, e.g. `gpt-4o-mini` |
| `AZURE_EMBEDDING_DEPLOYMENT` | The **shared** `text-embedding-3-small` deployment |

`AZURE_CHAT_DEPLOYMENT` and `AZURE_CHAT_MODEL_NAME` are different things. The
deployment is what you named it in Azure. The model is what it runs. DeepEval
needs both.

**4. Check the connection**

```
python check_setup.py
```

You want `Chat deployment: OK` and `Embedding deployment: OK`. If either says
`FAILED`, check for a trailing space in your key before anything else.

**5. Build the search index**

```
python -m warranty_app.build_index
```

Expect `Indexed 4 documents, 23 chunks`.

**6. Ask it something by hand**

```
python -m warranty_app.ask "How long is the standard warranty?"
```

**7. Run the supplied sample evaluation**

```
python sample_evaluation.py
```

Two questions through all four RAGAS metrics. Expect about a minute. Read this
file from top to bottom before starting Task 2 - it is a complete working
version of everything Task 2 asks for.

---

## What is in here

| File or folder | What it is | Do you edit it? |
| --- | --- | --- |
| `warranty_app/` | The assistant under test | **No** |
| `policy_documents/` | Four warranty policy documents | No |
| `evaluation_dataset.py` | Your question and ground truth pairs | Yes - Task 1 |
| `run_ragas_evaluation.py` | The evaluation script, five TODOs | Yes - Task 2 |
| `sample_evaluation.py` | Complete 2-question example | No - reference |
| `inspect_case.py` | Shows one saved case in full: context, answer, scores | No |
| `test_quality_gate.py` | DeepEval test suite, four TODOs | Yes - Task 4 |
| `segment_questions.py` | The same facts asked four ways | No |
| `fixed_config.py` | The team's corrected prompt | No - read it |
| `apply_fix.py` | Applies that fix, `--revert` undoes it | No |
| `diagnosis.md` | Your findings | Yes - Tasks 3, 4, 5 |
| `release_recommendation.md` | Your decision | Yes - Task 6 |
| `results/` | Where your CSV and saved-case files land | Output only |

**Do not change anything in `warranty_app/`.** It is the thing under test. If
you change it, your evidence stops meaning anything.

---

## Commands you will use

```
python evaluation_dataset.py               check your Task 1 dataset
python run_ragas_evaluation.py             Task 2 - the main evaluation
python inspect_case.py                     Task 3 - list all cases and scores
python inspect_case.py 4                   Task 3 - show row 4 in full
pytest test_quality_gate.py -v             Task 4 - run the gate
python apply_fix.py                        Task 4 - apply the team's fix
python apply_fix.py --revert               Task 4 - undo it
python run_ragas_evaluation.py --segments   Task 5 - the segment run
python inspect_case.py 7 --segments        Task 5 - show a segment case
```

---

## Two things worth knowing

**Evaluation runs cost time and tokens.** A 10-question run across four
metrics takes a few minutes. Your scores are saved to CSV so Tasks 3, 4 and 5
read the saved file instead of re-running. Do not re-run out of habit.

**The judge is not the assistant.** RAGAS and DeepEval both use a model to
score the assistant's output. That judge model is not the thing under test.
Keep the two separate in your head, especially when a score surprises you.

**Your evidence is saved for you.** Each evaluation run writes the full
evidence - the answer given, the chunks retrieved and the scores they produced
- to `results/ragas_cases.json`. `inspect_case.py` reads that file rather than
asking the assistant again. This matters, because the assistant behaves
differently once you apply the fix in Task 4, and you need the evidence that
actually produced your scores.

---

## Submission

Six items are marked:

- `evaluation_dataset.py`
- `run_ragas_evaluation.py`
- `results/ragas_scores.csv`
- `results/segment_scores.csv`
- `test_quality_gate.py`
- `diagnosis.md` and `release_recommendation.md`

Zip the project folder, but **exclude these before you zip**:

```
.env            your Azure key - never submit this
.venv/
__pycache__/
.pytest_cache/
.deepeval/
```

Keep `.env.example`, all source code, everything in `results/`, and your two
completed markdown deliverables.

On Linux or macOS:

```
zip -r submission.zip . -x '.env' -x '.venv/*' -x '*__pycache__*' -x '.pytest_cache/*' -x '.deepeval/*'
```

On Windows, select the files in Explorer, leave out the five items above, then
right-click and choose Send to, Compressed folder.

Leave your results files in place even if the numbers look odd. Unexpected
scores are findings, not mistakes to hide.
