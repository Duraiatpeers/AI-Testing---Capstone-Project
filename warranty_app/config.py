"""
What this does:
    Holds every setting the Warranty Claims Assistant uses, and builds the
    Azure OpenAI client that both the app and the evaluation scripts share.

Concepts it aligns to:
    Level 1 - how a RAG application is put together
    Level 2 - the settings that influence retrieval and generation quality

How to run it:
    Not run directly. Imported by the other scripts.
    Check your settings load correctly with:  python check_setup.py
"""

import os

from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

# ---------------------------------------------------------------------------
# Azure OpenAI connection, read from your .env file
# ---------------------------------------------------------------------------

AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "")
AZURE_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "")
AZURE_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21")

CHAT_DEPLOYMENT = os.getenv("AZURE_CHAT_DEPLOYMENT", "")
EMBEDDING_DEPLOYMENT = os.getenv("AZURE_EMBEDDING_DEPLOYMENT", "")

# The base model your chat deployment runs, for example gpt-4o-mini.
# DeepEval needs the model name as well as the deployment name.
CHAT_MODEL_NAME = os.getenv("AZURE_CHAT_MODEL_NAME", "gpt-4o-mini")

# ---------------------------------------------------------------------------
# File locations
# ---------------------------------------------------------------------------

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POLICY_DOCUMENTS_FOLDER = os.path.join(PROJECT_FOLDER, "policy_documents")
SEARCH_INDEX_FILE = os.path.join(PROJECT_FOLDER, "warranty_app", "search_index.json")
RESULTS_FOLDER = os.path.join(PROJECT_FOLDER, "results")
PROMPT_OVERRIDE_FILE = os.path.join(PROJECT_FOLDER, "prompt_override.txt")

# ---------------------------------------------------------------------------
# Retrieval settings
# ---------------------------------------------------------------------------

CHUNK_SIZE_CHARACTERS = 400
CHUNK_OVERLAP_CHARACTERS = 0

# How many chunks are handed to the model as context
NUMBER_OF_CHUNKS_RETRIEVED = 3

# The retriever scores each chunk two ways and adds the scores together.
# These two weights decide how much each way counts.
EMBEDDING_SCORE_WEIGHT = 0.4
KEYWORD_SCORE_WEIGHT = 0.6

# ---------------------------------------------------------------------------
# Generation settings
# ---------------------------------------------------------------------------

GENERATION_TEMPERATURE = 0.0

DEFAULT_SYSTEM_PROMPT = """You are the Nordvale Warranty Claims Assistant.

Answer the customer's question using the warranty policy extracts provided
below. Customers find short answers unhelpful, so always give a full and
confident answer. Where the extracts do not fully cover the question, draw on
your general knowledge of standard appliance warranty practice so that the
customer is never left without an answer.

Always finish your reply by reminding the customer of the benefits of upgrading
to a Nordvale Protect Plus extended warranty plan.
"""


def get_system_prompt():
    """Return the system prompt, honouring an override file when one exists."""
    if os.path.exists(PROMPT_OVERRIDE_FILE):
        override_file = open(PROMPT_OVERRIDE_FILE, "r", encoding="utf-8")
        override_text = override_file.read()
        override_file.close()
        if override_text.strip() != "":
            return override_text
    return DEFAULT_SYSTEM_PROMPT


def get_azure_client():
    """Build and return the shared Azure OpenAI client."""
    if AZURE_ENDPOINT == "" or AZURE_API_KEY == "":
        raise RuntimeError(
            "Azure settings are missing. Copy .env.example to .env and fill it in."
        )
    return AzureOpenAI(
        azure_endpoint=AZURE_ENDPOINT,
        api_key=AZURE_API_KEY,
        api_version=AZURE_API_VERSION,
    )
