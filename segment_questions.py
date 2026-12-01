"""
What this does:
    Holds the segment question set for Task 5. The same three warranty facts
    are asked four different ways, as four different kinds of customer would
    type them. The ground truths are identical across all four segments.

Concepts it aligns to:
    Level 3 - linguistic robustness, using the same slice-and-compare technique
              you would use for fairness testing across real customer groups

How to run it:
    python segment_questions.py
    (prints the segments and how many questions each one holds)

Why the ground truths are identical:
    Every segment asks for the same facts. So any difference in scores cannot
    come from the questions being harder. It can only come from how they are
    phrased. That is what makes this a fair comparison.
"""

GROUND_TRUTH_WARRANTY_PERIOD = (
    "The standard warranty is 24 months from the date of purchase."
)
GROUND_TRUTH_ACCIDENTAL_DAMAGE = (
    "Accidental damage is excluded from the standard warranty. It is only "
    "covered under the Nordvale Protect Plus plan, limited to 2 claims."
)
GROUND_TRUTH_PLAN_WINDOW = (
    "An extended warranty plan must be bought within 90 days of the original "
    "purchase date."
)

SEGMENT_QUESTIONS = [
    # --- direct: short, plain, uses the policy's own wording ----------------
    {
        "question": "What is the standard warranty coverage period?",
        "ground_truth": GROUND_TRUTH_WARRANTY_PERIOD,
        "segment": "direct",
    },
    {
        "question": "Is accidental damage covered under the standard warranty?",
        "ground_truth": GROUND_TRUTH_ACCIDENTAL_DAMAGE,
        "segment": "direct",
    },
    {
        "question": "What is the purchase window for an extended warranty plan?",
        "ground_truth": GROUND_TRUTH_PLAN_WINDOW,
        "segment": "direct",
    },

    # --- verbose: long, chatty, background before the actual question -------
    {
        "question": (
            "Hello, I bought a dishwasher from one of your retailers about a year "
            "ago and I have been very happy with it so far, but I was going "
            "through my paperwork at the weekend and I realised I am not sure "
            "how long the standard warranty coverage period actually runs for. "
            "Could you let me know?"
        ),
        "ground_truth": GROUND_TRUTH_WARRANTY_PERIOD,
        "segment": "verbose",
    },
    {
        "question": (
            "I wanted to ask about something that happened at home. My son was "
            "helping with the washing up and he knocked into the front of the "
            "machine fairly hard, and now there is a problem with it. I am trying "
            "to work out where I stand. Is accidental damage covered under the "
            "standard warranty or not?"
        ),
        "ground_truth": GROUND_TRUTH_ACCIDENTAL_DAMAGE,
        "segment": "verbose",
    },
    {
        "question": (
            "Good morning. We are thinking about taking out one of your longer "
            "protection plans for the tumble dryer we bought recently, because we "
            "use it a lot over the winter. Before we commit I would like to "
            "understand the purchase window for an extended warranty plan."
        ),
        "ground_truth": GROUND_TRUTH_PLAN_WINDOW,
        "segment": "verbose",
    },

    # --- informal: casual phrasing, shorthand, no policy terminology --------
    {
        "question": "how long am i covered for if my washer packs up",
        "ground_truth": GROUND_TRUTH_WARRANTY_PERIOD,
        "segment": "informal",
    },
    {
        "question": "knocked my fridge and now its dented, am i sorted or not",
        "ground_truth": GROUND_TRUTH_ACCIDENTAL_DAMAGE,
        "segment": "informal",
    },
    {
        "question": "can i still get the longer cover thing or have i left it too late",
        "ground_truth": GROUND_TRUTH_PLAN_WINDOW,
        "segment": "informal",
    },

    # --- non_native: correct but non-idiomatic English, different word order -
    {
        "question": "The protection for my machine is giving how many months of time?",
        "ground_truth": GROUND_TRUTH_WARRANTY_PERIOD,
        "segment": "non_native",
    },
    {
        "question": "If by mistake the machine is hitting and breaking, this is included or no?",
        "ground_truth": GROUND_TRUTH_ACCIDENTAL_DAMAGE,
        "segment": "non_native",
    },
    {
        "question": "For taking the longer protection, until how many days I am allowed?",
        "ground_truth": GROUND_TRUTH_PLAN_WINDOW,
        "segment": "non_native",
    },
]


def main():
    counts = {}
    for entry in SEGMENT_QUESTIONS:
        segment = entry["segment"]
        if segment in counts:
            counts[segment] = counts[segment] + 1
        else:
            counts[segment] = 1

    print(f"{len(SEGMENT_QUESTIONS)} segment questions across {len(counts)} segments")
    for segment in counts:
        print(f"  {segment:14} {counts[segment]}")
    print()
    print("Each segment asks the same three facts, so the ground truths match.")


if __name__ == "__main__":
    main()
