"""
What this does:
    Shows one evaluation case in full: the question, the chunks that were
    retrieved, the answer that came back, the ground truth, and the scores.
    Use this before you write any finding in Task 4.

Concepts it aligns to:
    Level 2 - a score tells you something is wrong; the retrieved context
              tells you what
    Level 3 - evidence must come from the run that produced the scores

How to run it:
    python inspect_case.py              list every case with its scores
    python inspect_case.py 4            show row 4 of your main run in full
    python inspect_case.py 4 --segments show row 4 of your segment run

Why this reads a saved file and does not ask the assistant again:
    The assistant's behaviour changes when you apply the fix in Task 5. If this
    script re-asked the question, you would be looking at one answer while
    reading the scores of a different one. Your evaluation run saved the real
    evidence to results/ragas_cases.json - that is what you see here.
"""

import json
import os
import sys

from warranty_app import config


def load_cases(cases_file_name):
    """Load the saved cases from the evaluation run."""
    cases_path = os.path.join(config.RESULTS_FOLDER, cases_file_name)
    if not os.path.exists(cases_path):
        print("No saved cases found at", cases_path)
        print()
        print("Run the evaluation first:")
        print("  python run_ragas_evaluation.py")
        print("  python run_ragas_evaluation.py --segments")
        return []
    cases_file = open(cases_path, "r", encoding="utf-8")
    cases = json.load(cases_file)
    cases_file.close()
    return cases


def print_case_list(cases):
    """Print a one line summary of every case, so you can pick one."""
    print(f"{len(cases)} saved cases. Lowest scores are usually the place to start.")
    print()
    header = f"{'row':>4}  {'group':14}"
    for name in ["context_recall", "context_precision", "faithfulness", "answer_relevancy"]:
        header = header + f"{name:>20}"
    print(header)
    print("-" * len(header))
    for case in cases:
        group = case.get("category", "") or case.get("segment", "")
        row_text = f"{case['row_number']:>4}  {group:14}"
        for name in ["context_recall", "context_precision", "faithfulness", "answer_relevancy"]:
            value = case["scores"].get(name)
            if value is None:
                row_text = row_text + f"{'-':>20}"
            else:
                row_text = row_text + f"{value:>20.3f}"
        print(row_text)
    print()
    print("Show one in full with:  python inspect_case.py <row>")


def print_one_case(case):
    """Print a single case in full."""
    print("=" * 78)
    print("QUESTION")
    print(" ", case["question"])
    print()
    print("GROUND TRUTH (what a correct answer should say)")
    print(" ", case["ground_truth"])
    print()
    print("SCORES FROM THE RUN THAT PRODUCED THIS EVIDENCE")
    for name in case["scores"]:
        value = case["scores"][name]
        if value is None:
            print(f"  {name:22} not scored")
        else:
            print(f"  {name:22} {value:.3f}")
    print()
    print("RETRIEVED CHUNKS - read these carefully")
    chunk_number = 1
    for chunk_text in case["retrieved_chunks"]:
        single_line = " ".join(chunk_text.split())
        print(f"  [{chunk_number}] {single_line}")
        print()
        chunk_number = chunk_number + 1
    print("ANSWER THE ASSISTANT GAVE")
    print(" ", case["answer"])
    print("=" * 78)
    print()
    print("Ask yourself: is the material needed to answer this present in the")
    print("chunks above? If it is not, that is a retrieval problem. If it is")
    print("present and the answer still went wrong, that is a generation problem.")


def main():
    use_segments = "--segments" in sys.argv
    cases_file_name = "segment_cases.json" if use_segments else "ragas_cases.json"
    cases = load_cases(cases_file_name)
    if len(cases) == 0:
        return

    row_arguments = []
    for argument in sys.argv[1:]:
        if argument != "--segments":
            row_arguments.append(argument)

    if len(row_arguments) == 0:
        print_case_list(cases)
        return

    row_number = int(row_arguments[0])
    if row_number < 1 or row_number > len(cases):
        print(f"Row {row_number} is out of range. There are {len(cases)} cases.")
        return

    print_one_case(cases[row_number - 1])


if __name__ == "__main__":
    main()
