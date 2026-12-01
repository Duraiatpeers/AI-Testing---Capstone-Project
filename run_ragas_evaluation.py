"""
What this does:
    Runs your evaluation dataset through the four core RAGAS metrics and saves
    the per-question scores so you can diagnose from them in Task 4.

Concepts it aligns to:
    Level 2 - RAG evaluation with RAGAS, and reading per-question scores
              rather than only an average

How to run it:
    python run_ragas_evaluation.py              (Task 3: your 10 questions)
    python run_ragas_evaluation.py --segments   (Task 6: the segment question set)


TASK 3 - FIVE TODOs
===================
There are five numbered TODO markers below. sample_evaluation.py is a complete
working version of all five at two-question scale. Copy its structure.

Do not change anything in warranty_app/. The assistant is the thing under test.
"""

import csv
import json
import os
import sys

from ragas.embeddings import OpenAIEmbeddings
from ragas.llms import llm_factory
from ragas.metrics.collections import (
    AnswerRelevancy,
    ContextPrecisionWithReference,
    ContextRecall,
    Faithfulness,
)

from evaluation_dataset import EVALUATION_QUESTIONS
from segment_questions import SEGMENT_QUESTIONS
from warranty_app import config
from warranty_app.assistant import answer_question

METRIC_NAMES = [
    "context_recall",
    "context_precision",
    "faithfulness",
    "answer_relevancy",
]


# ---------------------------------------------------------------------------
# TODO 1 - Collect the assistant's responses
# ---------------------------------------------------------------------------

def collect_responses(azure_client, questions):
    """
    Ask the assistant every question and collect what you need to score it.

    For each entry in `questions`, call:
        answer, retrieved_chunks = answer_question(entry["question"], azure_client)

    Return a list of dictionaries, one per question, each holding:
        question, answer, retrieved_chunks, ground_truth, category, segment

    Not every question set has both category and segment. Your Task 2 dataset
    has a category; the Task 6 segment set has a segment. Use
    entry.get("category", "") and entry.get("segment", "") so the same code
    works for both runs.

    Print progress as you go - a silent terminal is hard to trust while a
    run is working through 10 questions.
    """
    collected = []

    # TODO 1: write the loop here.

    return collected


# ---------------------------------------------------------------------------
# TODO 2 - Configure the judge model and the embedding model
# ---------------------------------------------------------------------------

def build_judge_and_embeddings(azure_client):
    """
    Build the model RAGAS uses to score, and the embedding model it needs.

    Use llm_factory(...) and OpenAIEmbeddings(...). The deployment names come
    from config.CHAT_DEPLOYMENT and config.EMBEDDING_DEPLOYMENT.

    If you get NaN or None scores later, this function is the first place to look.
    """
    judge_llm = None
    judge_embeddings = None

    # TODO 2: build and return the judge and the embeddings.

    return judge_llm, judge_embeddings


# ---------------------------------------------------------------------------
# TODO 3 - Build the four metrics
# ---------------------------------------------------------------------------

def build_metrics(judge_llm, judge_embeddings):
    """
    Return a dictionary of metric name to metric object, covering all four of
    METRIC_NAMES.

    Three of the four need only the judge. One of them also needs the
    embeddings. Work out which, and why that one is different.
    """
    metrics = {}

    # TODO 3: build the four metrics.

    return metrics


# ---------------------------------------------------------------------------
# TODO 4 - Score one question on all four metrics
# ---------------------------------------------------------------------------

def score_one_question(metrics, record):
    """
    Score a single collected record and return a dictionary of metric name
    to score.

    Each metric is scored by calling metric.score(...) with named arguments,
    and the number comes back on the result's .value attribute.

    The arguments differ per metric. This is the single most important thing
    in Task 3, so look them up rather than guessing:

        context_recall      user_input, retrieved_contexts, reference
        context_precision   user_input, reference, retrieved_contexts
        faithfulness        user_input, response, retrieved_contexts
        answer_relevancy    user_input, response

    Notice that answer_relevancy never sees the retrieved context, and that
    context_recall never sees the answer. Task 4 depends on you understanding
    why that matters.
    """
    scores = {}

    # TODO 4: score the record on each of the four metrics.

    return scores


# ---------------------------------------------------------------------------
# TODO 5 - Save the results
# ---------------------------------------------------------------------------

def save_results(output_path, scored_rows):
    """
    Write one row per question to `output_path` as CSV.

    Columns: question, category, segment, then the four metric names in
    METRIC_NAMES.

    Keep the segment column even on the Task 3 run, where it will be empty.
    Task 6 writes to the same function and needs the segment labels in the
    file - without them your segment results are unmarkable.

    Use the csv module. Create the results folder if it does not exist.
    """

    # TODO 5: write the CSV file.

    pass


# ---------------------------------------------------------------------------
# Supplied - you do not need to change anything below this line
# ---------------------------------------------------------------------------

def print_averages(scored_rows):
    """Print the average of each metric across all rows."""
    if len(scored_rows) == 0:
        print("No rows to average.")
        return

    print()
    print("Averages across", len(scored_rows), "questions:")
    for name in METRIC_NAMES:
        total = 0.0
        counted = 0
        for row in scored_rows:
            value = row.get(name)
            if value is not None:
                total = total + value
                counted = counted + 1
        if counted == 0:
            print(f"  {name:20} no scores")
        else:
            print(f"  {name:20} {total / counted:.3f}")


def print_averages_by_group(scored_rows, group_key):
    """Print the average of each metric, grouped by one column."""
    group_names = []
    for row in scored_rows:
        if row[group_key] not in group_names:
            group_names.append(row[group_key])

    print()
    header = f"{group_key:16}"
    for name in METRIC_NAMES:
        header = header + f"{name:>20}"
    print(header)
    print("-" * len(header))

    for group_name in group_names:
        row_text = f"{group_name:16}"
        for name in METRIC_NAMES:
            total = 0.0
            counted = 0
            for row in scored_rows:
                if row[group_key] == group_name and row.get(name) is not None:
                    total = total + row[name]
                    counted = counted + 1
            if counted == 0:
                row_text = row_text + f"{'-':>20}"
            else:
                row_text = row_text + f"{total / counted:>20.3f}"
        print(row_text)


def save_full_cases(cases_file_name, collected, scored_rows):
    """
    Save the complete evidence for every question: the answer the assistant
    actually gave, the chunks it actually retrieved, and the scores those
    produced.

    This matters. The assistant's behaviour changes when you apply the fix in
    Task 5, so re-asking a question later would show you different evidence
    from the evidence that produced your scores. inspect_case.py reads this
    file instead of asking again.
    """
    cases = []
    position = 0
    for record in collected:
        case = {
            "row_number": position + 1,
            "question": record["question"],
            "ground_truth": record["ground_truth"],
            "answer": record["answer"],
            "retrieved_chunks": record["retrieved_chunks"],
            "category": record.get("category", ""),
            "segment": record.get("segment", ""),
            "scores": {},
        }
        for name in METRIC_NAMES:
            case["scores"][name] = scored_rows[position].get(name)
        cases.append(case)
        position = position + 1

    cases_path = os.path.join(config.RESULTS_FOLDER, cases_file_name)
    os.makedirs(config.RESULTS_FOLDER, exist_ok=True)
    cases_file = open(cases_path, "w", encoding="utf-8")
    json.dump(cases, cases_file, indent=2)
    cases_file.close()
    print("Saved", cases_path)


def run_evaluation(questions, output_file_name, cases_file_name, group_key):
    """Collect, score and save. Shared by the main run and the segment run."""
    azure_client = config.get_azure_client()

    judge_llm, judge_embeddings = build_judge_and_embeddings(azure_client)
    if judge_llm is None:
        print("TODO 2 is not done yet: build_judge_and_embeddings returned nothing.")
        return

    metrics = build_metrics(judge_llm, judge_embeddings)
    missing_metrics = []
    for name in METRIC_NAMES:
        if name not in metrics:
            missing_metrics.append(name)
    if len(missing_metrics) > 0:
        print("TODO 3 is not done yet. Missing metrics:", ", ".join(missing_metrics))
        return

    collected = collect_responses(azure_client, questions)
    if len(collected) == 0:
        print("TODO 1 is not done yet: collect_responses returned nothing.")
        return

    scored_rows = []
    position = 0
    for record in collected:
        position = position + 1
        print(f"  scoring {position} of {len(collected)}")
        scores = score_one_question(metrics, record)
        row = {
            "question": record["question"],
            "category": record.get("category", ""),
            "segment": record.get("segment", ""),
        }
        for name in METRIC_NAMES:
            row[name] = scores.get(name)
        scored_rows.append(row)

    output_path = os.path.join(config.RESULTS_FOLDER, output_file_name)
    save_results(output_path, scored_rows)
    save_full_cases(cases_file_name, collected, scored_rows)

    if os.path.exists(output_path):
        print()
        print("Saved", output_path)
    else:
        print()
        print("TODO 5 is not done yet: no CSV file was written.")

    print_averages(scored_rows)
    if group_key is not None:
        print_averages_by_group(scored_rows, group_key)


def main():
    running_segments = "--segments" in sys.argv

    if running_segments:
        print("Running the SEGMENT evaluation (Task 6).")
        run_evaluation(
            SEGMENT_QUESTIONS, "segment_scores.csv", "segment_cases.json", "segment"
        )
    else:
        print("Running the MAIN evaluation (Task 3) on your 10 questions.")
        if len(EVALUATION_QUESTIONS) < 10:
            print(f"Warning: you only have {len(EVALUATION_QUESTIONS)} questions. Task 2 asks for 10.")
        run_evaluation(
            EVALUATION_QUESTIONS, "ragas_scores.csv", "ragas_cases.json", "category"
        )


if __name__ == "__main__":
    main()
