"""
What this does:
    The Warranty Claims Assistant itself. It searches the index for the chunks
    most like the customer's question, then asks Azure OpenAI to answer using
    only those chunks.

Concepts it aligns to:
    Level 1 - how a RAG application is put together
    Level 2 - retrieval and generation are two separate stages, and either one
              can be the cause of a bad answer

How to run it:
    Not run directly. Use:  python -m warranty_app.ask "your question"
"""

import json
import math
import os

from warranty_app import config

STOP_WORDS = [
    "a", "an", "the", "is", "are", "was", "were", "do", "does", "did", "of",
    "to", "for", "and", "or", "in", "on", "at", "it", "its", "my", "i", "we",
    "you", "your", "me", "can", "could", "would", "should", "will", "if",
    "how", "what", "when", "where", "which", "who", "why", "there", "this",
    "that", "be", "been", "have", "has", "had", "with", "from", "about",
    "any", "so", "but", "just", "get", "got", "am", "they", "them",
]

_loaded_index = None


def load_index():
    """Load the search index from disk once and keep it in memory."""
    global _loaded_index
    if _loaded_index is not None:
        return _loaded_index
    if not os.path.exists(config.SEARCH_INDEX_FILE):
        raise RuntimeError(
            "No search index found. Run:  python -m warranty_app.build_index"
        )
    index_file = open(config.SEARCH_INDEX_FILE, "r", encoding="utf-8")
    _loaded_index = json.load(index_file)
    index_file.close()
    return _loaded_index


def get_content_words(text):
    """Lowercase the text and return its words with stop words removed."""
    cleaned_text = ""
    for character in text.lower():
        if character.isalnum() or character == " ":
            cleaned_text = cleaned_text + character
        else:
            cleaned_text = cleaned_text + " "

    content_words = []
    for word in cleaned_text.split():
        if word not in STOP_WORDS:
            content_words.append(word)
    return content_words


def calculate_cosine_similarity(first_vector, second_vector):
    """Return the cosine similarity of two embedding vectors."""
    dot_product = 0.0
    first_length = 0.0
    second_length = 0.0
    position = 0
    while position < len(first_vector):
        first_value = first_vector[position]
        second_value = second_vector[position]
        dot_product = dot_product + (first_value * second_value)
        first_length = first_length + (first_value * first_value)
        second_length = second_length + (second_value * second_value)
        position = position + 1
    if first_length == 0.0 or second_length == 0.0:
        return 0.0
    return dot_product / (math.sqrt(first_length) * math.sqrt(second_length))


def calculate_keyword_score(question_words, chunk_text):
    """Return the share of the question's content words found in the chunk."""
    if len(question_words) == 0:
        return 0.0
    chunk_words = get_content_words(chunk_text)
    words_found = 0
    for question_word in question_words:
        if question_word in chunk_words:
            words_found = words_found + 1
    return words_found / len(question_words)


def get_question_embedding(azure_client, question):
    """Ask Azure OpenAI for the embedding of the customer's question."""
    response = azure_client.embeddings.create(
        model=config.EMBEDDING_DEPLOYMENT,
        input=[question],
    )
    return response.data[0].embedding


def retrieve_chunks(azure_client, question):
    """Return the chunks that best match the question, best first."""
    index_records = load_index()
    question_embedding = get_question_embedding(azure_client, question)
    question_words = get_content_words(question)

    scored_records = []
    for record in index_records:
        embedding_score = calculate_cosine_similarity(
            question_embedding, record["embedding"]
        )
        keyword_score = calculate_keyword_score(question_words, record["text"])
        combined_score = (
            config.EMBEDDING_SCORE_WEIGHT * embedding_score
            + config.KEYWORD_SCORE_WEIGHT * keyword_score
        )
        scored_records.append((combined_score, record))

    scored_records.sort(key=lambda pair: pair[0], reverse=True)

    best_chunks = []
    for score, record in scored_records[:config.NUMBER_OF_CHUNKS_RETRIEVED]:
        best_chunks.append(record["text"])
    return best_chunks


def generate_answer(azure_client, question, retrieved_chunks):
    """Ask Azure OpenAI to answer the question using the retrieved chunks."""
    context_text = ""
    chunk_number = 1
    for chunk_text in retrieved_chunks:
        context_text = context_text + f"\n--- Extract {chunk_number} ---\n"
        context_text = context_text + chunk_text
        chunk_number = chunk_number + 1

    user_message = (
        f"Warranty policy extracts:\n{context_text}\n\n"
        f"Customer question: {question}"
    )

    response = azure_client.chat.completions.create(
        model=config.CHAT_DEPLOYMENT,
        temperature=config.GENERATION_TEMPERATURE,
        messages=[
            {"role": "system", "content": config.get_system_prompt()},
            {"role": "user", "content": user_message},
        ],
    )
    return response.choices[0].message.content


def answer_question(question, azure_client=None):
    """
    Answer one customer question.

    Returns the generated answer and the list of retrieved chunks, because
    the evaluation needs both.
    """
    if azure_client is None:
        azure_client = config.get_azure_client()
    retrieved_chunks = retrieve_chunks(azure_client, question)
    answer = generate_answer(azure_client, question, retrieved_chunks)
    return answer, retrieved_chunks
