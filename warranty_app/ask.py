"""
What this does:
    Asks the Warranty Claims Assistant a single question from the command line
    and prints the answer together with the chunks it retrieved.

Concepts it aligns to:
    Level 2 - looking at retrieved context, not just the answer

How to run it:
    python -m warranty_app.ask "How long is the standard warranty?"
"""

import sys

from warranty_app.assistant import answer_question


def main():
    if len(sys.argv) < 2:
        print('Usage: python -m warranty_app.ask "your question here"')
        return

    question = sys.argv[1]
    answer, retrieved_chunks = answer_question(question)

    print()
    print("QUESTION")
    print(question)
    print()
    print("RETRIEVED CHUNKS")
    chunk_number = 1
    for chunk_text in retrieved_chunks:
        single_line = " ".join(chunk_text.split())
        print(f"  [{chunk_number}] {single_line[:200]}")
        chunk_number = chunk_number + 1
    print()
    print("ANSWER")
    print(answer)
    print()


if __name__ == "__main__":
    main()
