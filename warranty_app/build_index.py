"""
What this does:
    Reads the four warranty policy documents, splits each one into chunks,
    asks Azure OpenAI for an embedding of every chunk, and saves everything
    to search_index.json so the assistant can search it later.

Concepts it aligns to:
    Level 1 - how a RAG application is put together
    Level 2 - chunking as a quality decision, not a technical detail

How to run it:
    python -m warranty_app.build_index
"""

import json
import os

from warranty_app import config


def read_policy_documents():
    """Return a list of (document_name, document_text) pairs."""
    documents = []
    file_names = sorted(os.listdir(config.POLICY_DOCUMENTS_FOLDER))
    for file_name in file_names:
        if not file_name.endswith(".txt"):
            continue
        full_path = os.path.join(config.POLICY_DOCUMENTS_FOLDER, file_name)
        document_file = open(full_path, "r", encoding="utf-8")
        document_text = document_file.read()
        document_file.close()
        documents.append((file_name, document_text))
    return documents


def split_into_chunks(document_text):
    """Split one document into fixed size chunks of characters."""
    chunks = []
    start_position = 0
    step = config.CHUNK_SIZE_CHARACTERS - config.CHUNK_OVERLAP_CHARACTERS
    while start_position < len(document_text):
        end_position = start_position + config.CHUNK_SIZE_CHARACTERS
        chunk_text = document_text[start_position:end_position]
        if chunk_text.strip() != "":
            chunks.append(chunk_text)
        start_position = start_position + step
    return chunks


def get_embeddings_for_chunks(azure_client, chunk_texts):
    """Ask Azure OpenAI for one embedding vector per chunk."""
    embeddings = []
    batch_size = 16
    position = 0
    while position < len(chunk_texts):
        batch = chunk_texts[position:position + batch_size]
        response = azure_client.embeddings.create(
            model=config.EMBEDDING_DEPLOYMENT,
            input=batch,
        )
        for item in response.data:
            embeddings.append(item.embedding)
        position = position + batch_size
    return embeddings


def build_index():
    """Build the search index and save it to disk."""
    azure_client = config.get_azure_client()
    documents = read_policy_documents()

    all_chunk_records = []
    for document_name, document_text in documents:
        chunks = split_into_chunks(document_text)
        chunk_number = 0
        for chunk_text in chunks:
            record = {
                "document_name": document_name,
                "chunk_number": chunk_number,
                "text": chunk_text,
            }
            all_chunk_records.append(record)
            chunk_number = chunk_number + 1

    chunk_texts = []
    for record in all_chunk_records:
        chunk_texts.append(record["text"])

    embeddings = get_embeddings_for_chunks(azure_client, chunk_texts)

    position = 0
    for record in all_chunk_records:
        record["embedding"] = embeddings[position]
        position = position + 1

    index_file = open(config.SEARCH_INDEX_FILE, "w", encoding="utf-8")
    json.dump(all_chunk_records, index_file)
    index_file.close()

    print(f"Indexed {len(documents)} documents, {len(all_chunk_records)} chunks")


if __name__ == "__main__":
    build_index()
