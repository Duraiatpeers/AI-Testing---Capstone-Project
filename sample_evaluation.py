"""
What this does:
    A complete, working RAGAS evaluation of two questions. This is your
    reference for Task 2. Everything run_ragas_evaluation.py asks you to build
    is shown here at small scale. You are allowed to copy this structure.

Concepts it aligns to:
    Level 2 - the four core RAGAS metrics and the inputs each one consumes

How to run it:
    python sample_evaluation.py
"""

from ragas.embeddings import OpenAIEmbeddings
from ragas.llms import llm_factory
from ragas.metrics.collections import (
    AnswerRelevancy,
    ContextPrecisionWithReference,
    ContextRecall,
    Faithfulness,
)

from warranty_app import config
from warranty_app.assistant import answer_question

# Two questions with known correct answers, so you can see the shape of a run.
SAMPLE_QUESTIONS = [
    {
        "question": "How long is the standard warranty on a new large kitchen appliance?",
        "ground_truth": "The standard warranty is 24 months from the date of purchase for large kitchen and laundry appliances.",
    },
    {
        "question": "How many approved claims are allowed in a 12 month period?",
        "ground_truth": "A maximum of 3 approved claims in any rolling 12 month period.",
    },
]


def build_judge_and_embeddings(azure_client):
    """
    Build the judge model and the embedding model that RAGAS uses to score.

    Note that the judge is a model scoring another model's output. It is not
    the assistant under test. Keep the two clearly separate in your head.
    """
    judge_llm = llm_factory(
        config.CHAT_DEPLOYMENT,
        provider="openai",
        client=azure_client,
    )
    judge_embeddings = OpenAIEmbeddings(
        client=azure_client,
        model=config.EMBEDDING_DEPLOYMENT,
    )
    return judge_llm, judge_embeddings


def build_metrics(judge_llm, judge_embeddings):
    """
    Build the four core metrics.

    Look at what each one is given when it is scored, further down. The inputs
    tell you what each metric can and cannot see:

      context_recall      question, retrieved context, ground truth
      context_precision   question, ground truth, retrieved context
      faithfulness        question, answer, retrieved context
      answer_relevancy    question, answer         (no context at all)

    The first two can only tell you about retrieval. The last one can only tell
    you about the answer. That split is what makes diagnosis possible.
    """
    metrics = {
        "context_recall": ContextRecall(llm=judge_llm),
        "context_precision": ContextPrecisionWithReference(llm=judge_llm),
        "faithfulness": Faithfulness(llm=judge_llm),
        "answer_relevancy": AnswerRelevancy(llm=judge_llm, embeddings=judge_embeddings),
    }
    return metrics


def score_one_question(metrics, question, answer, retrieved_chunks, ground_truth):
    """Score a single question on all four metrics and return the scores."""
    scores = {}

    result = metrics["context_recall"].score(
        user_input=question,
        retrieved_contexts=retrieved_chunks,
        reference=ground_truth,
    )
    scores["context_recall"] = result.value

    result = metrics["context_precision"].score(
        user_input=question,
        reference=ground_truth,
        retrieved_contexts=retrieved_chunks,
    )
    scores["context_precision"] = result.value

    result = metrics["faithfulness"].score(
        user_input=question,
        response=answer,
        retrieved_contexts=retrieved_chunks,
    )
    scores["faithfulness"] = result.value

    result = metrics["answer_relevancy"].score(
        user_input=question,
        response=answer,
    )
    scores["answer_relevancy"] = result.value

    return scores


def main():
    azure_client = config.get_azure_client()
    judge_llm, judge_embeddings = build_judge_and_embeddings(azure_client)
    metrics = build_metrics(judge_llm, judge_embeddings)

    print("Running the sample evaluation on 2 questions. This takes about a minute.")
    print()

    metric_names = ["context_recall", "context_precision", "faithfulness", "answer_relevancy"]
    header = f"{'question':46}"
    for name in metric_names:
        header = header + f"{name:>20}"
    print(header)
    print("-" * len(header))

    for entry in SAMPLE_QUESTIONS:
        question = entry["question"]
        ground_truth = entry["ground_truth"]

        answer, retrieved_chunks = answer_question(question, azure_client)
        scores = score_one_question(
            metrics, question, answer, retrieved_chunks, ground_truth
        )

        row = f"{question[:44]:46}"
        for name in metric_names:
            row = row + f"{scores[name]:>20.3f}"
        print(row)

    print()
    print("That is one full evaluation loop. Task 2 is the same thing over 10 questions,")
    print("with the per-question scores written to results/ragas_scores.csv.")


if __name__ == "__main__":
    main()
