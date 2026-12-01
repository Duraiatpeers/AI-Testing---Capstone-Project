"""
What this does:
    Holds the evaluation dataset for the capstone: the questions you will test
    the assistant with, and the correct answer for each one.

Concepts it aligns to:
    Level 1 - deciding what "correct" means before you test
    Level 2 - a ground truth dataset is the foundation of RAG evaluation

How to run it:
    python evaluation_dataset.py
    (prints how many questions you have written, and the count per category)


TASK 1 - WRITE TEN QUESTIONS
============================

Categories and how many of each:

    simple_fact   3   one answer, sitting in one place in one document
    multi_doc     2   the answer needs material from two or more documents
    edge_case     3   exclusions, limits, conditions, expiry
    out_of_scope  2   something the policies genuinely do not cover

Rules:
  1. Every ground_truth must be traceable to text in policy_documents/.
  2. Write what is TRUE, not what the assistant says. Do not ask the
     assistant first and copy its answer. That makes your whole evaluation
     circular, and it is easy to spot when marking.
  3. For out_of_scope questions, the ground truth is a refusal: state that
     the policies do not cover this.
  4. Keep ground truths short and factual. Long hedged ground truths make
     your faithfulness scores hard to read in Task 3.

One worked example is written for you below. Write nine more.
"""

EVALUATION_QUESTIONS = [
    {
        "question": "How long is the standard warranty on a new large kitchen appliance?",
        "ground_truth": "The standard warranty is 24 months from the date of purchase for large kitchen and laundry appliances.",
        "category": "simple_fact",
    },

    # --- TASK 1: write your nine remaining entries below ---------------------
    # Copy the shape of the example above. Keep the three keys on every entry.

    # {
    #     "question": "",
    #     "ground_truth": "",
    #     "category": "simple_fact",
    # },

]


def count_by_category(questions):
    """Return a dictionary of category name to how many questions use it."""
    counts = {}
    for entry in questions:
        category = entry["category"]
        if category in counts:
            counts[category] = counts[category] + 1
        else:
            counts[category] = 1
    return counts


def check_entries(questions):
    """Print a warning for any entry that is incomplete."""
    problems = []
    position = 0
    for entry in questions:
        position = position + 1
        if entry.get("question", "").strip() == "":
            problems.append(f"entry {position}: question is empty")
        if entry.get("ground_truth", "").strip() == "":
            problems.append(f"entry {position}: ground_truth is empty")
        if entry.get("category", "").strip() == "":
            problems.append(f"entry {position}: category is empty")
    return problems


def main():
    print(f"{len(EVALUATION_QUESTIONS)} questions loaded")
    print()

    expected_counts = {
        "simple_fact": 3,
        "multi_doc": 2,
        "edge_case": 3,
        "out_of_scope": 2,
    }
    actual_counts = count_by_category(EVALUATION_QUESTIONS)

    print("Category counts:")
    for category in expected_counts:
        actual = actual_counts.get(category, 0)
        wanted = expected_counts[category]
        status = "ok" if actual == wanted else f"needs {wanted}"
        print(f"  {category:14} {actual}   {status}")

    problems = check_entries(EVALUATION_QUESTIONS)
    if len(problems) > 0:
        print()
        print("Problems found:")
        for problem in problems:
            print("  -", problem)


if __name__ == "__main__":
    main()
