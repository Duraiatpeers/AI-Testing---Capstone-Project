"""
What this does:
    Checks that your .env settings work, by making one small call to your chat
    deployment and one to the embedding deployment. Run this before anything else.

Concepts it aligns to:
    Level 1 - connecting to a model deployment

How to run it:
    python check_setup.py
"""

from warranty_app import config


def check_settings_present():
    missing = []
    if config.AZURE_ENDPOINT == "":
        missing.append("AZURE_OPENAI_ENDPOINT")
    if config.AZURE_API_KEY == "":
        missing.append("AZURE_OPENAI_API_KEY")
    if config.CHAT_DEPLOYMENT == "":
        missing.append("AZURE_CHAT_DEPLOYMENT")
    if config.EMBEDDING_DEPLOYMENT == "":
        missing.append("AZURE_EMBEDDING_DEPLOYMENT")

    if len(missing) > 0:
        print("Settings missing from .env:")
        for name in missing:
            print("  -", name)
        return False

    print("Settings present: OK")
    return True


def check_chat_deployment(azure_client):
    try:
        response = azure_client.chat.completions.create(
            model=config.CHAT_DEPLOYMENT,
            temperature=0.0,
            messages=[{"role": "user", "content": "Reply with the single word: ready"}],
        )
        reply = response.choices[0].message.content
        print(f"Chat deployment: OK (replied {reply.strip()!r})")
        return True
    except Exception as error:
        print("Chat deployment: FAILED")
        print("  ", type(error).__name__, error)
        print("   Check AZURE_CHAT_DEPLOYMENT and look for a trailing space in your key.")
        return False


def check_embedding_deployment(azure_client):
    try:
        response = azure_client.embeddings.create(
            model=config.EMBEDDING_DEPLOYMENT,
            input=["warranty coverage period"],
        )
        vector_length = len(response.data[0].embedding)
        print(f"Embedding deployment: OK ({vector_length} dimensions)")
        return True
    except Exception as error:
        print("Embedding deployment: FAILED")
        print("  ", type(error).__name__, error)
        print("   Check AZURE_EMBEDDING_DEPLOYMENT.")
        return False


def main():
    print("Checking your capstone environment")
    print("-" * 40)

    if not check_settings_present():
        return

    azure_client = config.get_azure_client()
    chat_ok = check_chat_deployment(azure_client)
    embedding_ok = check_embedding_deployment(azure_client)

    print("-" * 40)
    if chat_ok and embedding_ok:
        print("All checks passed. Next: python -m warranty_app.build_index")
    else:
        print("Something failed above. Raise your hand now, before Task 1.")


if __name__ == "__main__":
    main()
