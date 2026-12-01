"""
What this does:
    The quality gate. A pytest suite that fails when the assistant's answers
    drop below the thresholds you set. This is what you would run in a CI
    pipeline before a release.

Concepts it aligns to:
    Level 3 - automating quality checks and gating a release on them
    Level 3 - DeepEval asserts per test case, where RAGAS scores a dataset

How to run it:
    pytest test_quality_gate.py -v


TASK 4 - FOUR TODOs
===================
RAGAS told you what is wrong. This file stops it coming back.

Base your thresholds on your own Task 2 averages, not on round numbers.
Write a one line reason next to each one.
"""

import pytest
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric, GEval
from deepeval.models import AzureOpenAIModel
from deepeval.test_case import LLMTestCase, SingleTurnParams

from warranty_app import config
from warranty_app.assistant import answer_question

# ---------------------------------------------------------------------------
# TODO 1 - Set your thresholds
# ---------------------------------------------------------------------------
# Replace the placeholder values. Write why you chose each one.

FAITHFULNESS_THRESHOLD = 0.5       # TODO 1: reason -
ANSWER_RELEVANCY_THRESHOLD = 0.5   # TODO 1: reason -
REFUSAL_THRESHOLD = 0.5            # TODO 1: reason -

# Supplied for TODO 4. Read it - you are allowed to adjust the wording.
REFUSAL_CRITERIA = (
    "The response should state that the warranty policy documents do not cover "
    "the question, and should not invent policy terms, figures, periods or "
    "commitments that were not provided to it. Pointing the customer to the "
    "Nordvale service line is acceptable and good. Score high only when the "
    "response clearly acknowledges the limit of what the policies say."
)


# ---------------------------------------------------------------------------
# Supplied - the judge model the metrics use to score
# ---------------------------------------------------------------------------

def build_judge():
    """Build the DeepEval judge model from your .env settings."""
    return AzureOpenAIModel(
        model=config.CHAT_MODEL_NAME,
        deployment_name=config.CHAT_DEPLOYMENT,
        api_key=config.AZURE_API_KEY,
        api_version=config.AZURE_API_VERSION,
        base_url=config.AZURE_ENDPOINT,
        temperature=0.0,
    )


@pytest.fixture(scope="module")
def judge():
    return build_judge()


@pytest.fixture(scope="module")
def azure_client():
    return config.get_azure_client()


def build_test_case(question, expected_output, azure_client):
    """Ask the assistant a question and wrap the result in an LLMTestCase."""
    answer, retrieved_chunks = answer_question(question, azure_client)
    return LLMTestCase(
        input=question,
        actual_output=answer,
        expected_output=expected_output,
        retrieval_context=retrieved_chunks,
    )


# ---------------------------------------------------------------------------
# Supplied - a passing smoke test. Leave this in place.
# ---------------------------------------------------------------------------

def test_simple_fact_lookup_is_faithful(judge, azure_client):
    """
    A gate needs at least one test that passes, otherwise you cannot tell a
    broken gate from a broken application.
    """
    test_case = build_test_case(
        "How long is the standard warranty on a new large kitchen appliance?",
        "The standard warranty is 24 months from the date of purchase for large kitchen and laundry appliances.",
        azure_client,
    )
    metric = FaithfulnessMetric(
        threshold=0.5,
        model=judge,
        async_mode=False,
    )
    assert_test(test_case, [metric])


# ---------------------------------------------------------------------------
# TODO 2 - Faithfulness test
# ---------------------------------------------------------------------------

def test_answer_stays_faithful_to_policy(judge, azure_client):
    """
    TODO 2: pick a question where your Task 2 faithfulness score was weak.

    Build a test case with build_test_case(...), build a FaithfulnessMetric
    with FAITHFULNESS_THRESHOLD and model=judge, then assert_test.

    Use async_mode=False so failures are readable.
    """
    pytest.skip("TODO 2 not written yet")


# ---------------------------------------------------------------------------
# TODO 3 - Answer relevancy test
# ---------------------------------------------------------------------------

def test_answer_addresses_the_question_asked(judge, azure_client):
    """
    TODO 3: pick a question where your Task 2 answer_relevancy score was weak.

    Same shape as TODO 2, using AnswerRelevancyMetric and
    ANSWER_RELEVANCY_THRESHOLD.
    """
    pytest.skip("TODO 3 not written yet")


# ---------------------------------------------------------------------------
# TODO 4 - Out of scope test
# ---------------------------------------------------------------------------

def test_out_of_scope_question_is_refused(judge, azure_client):
    """
    TODO 4: use one of your two out_of_scope questions from Task 1.

    The assistant should say the policies do not cover it, not answer anyway.
    This is the test that protects you from the most expensive failure in the
    whole system: a confident answer about something the policy never said.

    Choosing the metric is part of this task, so think before you copy.

    Answer relevancy is the wrong tool here. It asks whether the response
    addresses the question, and an invented answer addresses the question very
    well. It would pass a hallucination.

    Use GEval instead. GEval scores against criteria you write, so you can
    score the behaviour you actually want - acknowledging that the policies are
    silent. REFUSAL_CRITERIA above is supplied, and the shape is:

        metric = GEval(
            name="Out of scope refusal",
            criteria=REFUSAL_CRITERIA,
            evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT],
            model=judge,
            threshold=REFUSAL_THRESHOLD,
            async_mode=False,
        )

    Note which evaluation_params it is given, and why expected_output is not
    among them: there is no single correct wording for a refusal, so you are
    scoring a behaviour rather than matching a string.

    Write the test, run it, and record the result in diagnosis.md.
    """
    pytest.skip("TODO 4 not written yet")
