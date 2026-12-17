
from pathlib import Path
import hashlib

import chromadb
import ollama


# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
VECTOR_DB_PATH = PROJECT_ROOT / "data" / "buywise_vector_db"

client = chromadb.PersistentClient(
    path=str(VECTOR_DB_PATH)
)

# Preserve the existing collection and its data.
collection = client.get_or_create_collection(
    name="buywise_product_knowledge",
    metadata={
        "description": "BuyWise AI product knowledge base"
    }
)


# --------------------------------------------------
# MODEL CONFIGURATION
# --------------------------------------------------

EMBEDDING_MODEL = "nomic-embed-text"

DEFAULT_MAX_DISTANCE = 0.65


# --------------------------------------------------
# EMBEDDING GENERATION
# --------------------------------------------------

def generate_embedding(text: str):

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Embedding text cannot be empty.")

    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input=text.strip()
    )

    embeddings = response.get("embeddings", [])

    if not embeddings:
        raise ValueError(
            "Ollama did not return a valid embedding."
        )

    return embeddings[0]


# --------------------------------------------------
# ADD OR UPDATE KNOWLEDGE
# --------------------------------------------------

def add_knowledge(
    document_id: str,
    content: str,
    metadata: dict | None = None
):

    if not document_id or not document_id.strip():
        raise ValueError("Document ID cannot be empty.")

    if not content or not content.strip():
        raise ValueError("Knowledge content cannot be empty.")

    embedding = generate_embedding(content)

    collection.upsert(
        ids=[document_id],
        documents=[content.strip()],
        embeddings=[embedding],
        metadatas=[metadata or {}]
    )

    return {
        "status": "success",
        "document_id": document_id
    }


# --------------------------------------------------
# ADD WEB KNOWLEDGE
# --------------------------------------------------

def add_web_knowledge(
    title: str,
    content: str,
    source_url: str,
    source_domain: str = "unknown",
    topic: str = "general",
    retrieved_at: str | None = None
):
    """
    Save web research in the existing ChromaDB collection.

    The URL generates a stable ID.
    Repeated URLs update the existing record instead
    of creating duplicate entries.
    """

    if not source_url or not source_url.strip():
        raise ValueError("Source URL cannot be empty.")

    if not content or not content.strip():
        raise ValueError("Web content cannot be empty.")

    if not title or not title.strip():
        title = "Untitled web result"

    url = source_url.strip()

    # Stable ID based on URL.
    url_hash = hashlib.sha256(
        url.encode("utf-8")
    ).hexdigest()

    document_id = f"web_{url_hash}"

    from datetime import datetime, timezone

    if not retrieved_at:
        retrieved_at = datetime.now(
            timezone.utc
        ).isoformat()

    metadata = {
        "source": "web",
        "source_url": url,
        "source_domain": source_domain,
        "title": title[:200],
        "document_type": "web_knowledge",
        "topic": topic[:150],
        "retrieved_at": retrieved_at
    }

    result = add_knowledge(
        document_id=document_id,
        content=content,
        metadata=metadata
    )

    return {
        "status": "saved",
        "document_id": document_id,
        "source_url": url
    }


# --------------------------------------------------
# SEARCH KNOWLEDGE
# --------------------------------------------------

def search_knowledge(
    query: str,
    n_results: int = 3,
    max_distance: float | None = DEFAULT_MAX_DISTANCE
):

    if not isinstance(query, str) or not query.strip():
        return []

    total_documents = collection.count()

    if total_documents == 0 or n_results <= 0:
        return []

    query_embedding = generate_embedding(query)

    result_limit = min(n_results, total_documents)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=result_limit,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    knowledge = []

    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for i in range(len(ids)):

        content = documents[i]

        if not content:
            continue

        distance = distances[i]

        if (
            max_distance is not None
            and distance is not None
            and distance > max_distance
        ):
            continue

        knowledge.append({
            "id": ids[i],
            "content": content,
            "metadata": metadatas[i] or {},
            "distance": distance
        })

    knowledge.sort(
        key=lambda item: (
            item["distance"]
            if item["distance"] is not None
            else float("inf")
        )
    )

    return knowledge


# --------------------------------------------------
# GET KNOWLEDGE COUNT
# --------------------------------------------------

def get_knowledge_count():
    return collection.count()


# --------------------------------------------------
# GET WEB KNOWLEDGE COUNT
# --------------------------------------------------

def get_web_knowledge_count():

    results = collection.get(
        where={
            "document_type": "web_knowledge"
        },
        include=["metadatas"]
    )

    return len(results.get("ids", []))
