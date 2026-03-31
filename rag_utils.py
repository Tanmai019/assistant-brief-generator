import os
import math
from openai import OpenAI

DOCS_FOLDER = "docs"
EMBEDDING_MODEL = "text-embedding-3-small"


def load_documents(folder_path=DOCS_FOLDER):
    docs = []
    if not os.path.exists(folder_path):
        return docs

    for filename in os.listdir(folder_path):
        if filename.endswith(".txt"):
            full_path = os.path.join(folder_path, filename)
            with open(full_path, "r", encoding="utf-8") as f:
                text = f.read().strip()
                docs.append({
                    "source": filename,
                    "text": text
                })
    return docs


def chunk_text(text, chunk_size=120):
    words = text.split()
    chunks = []
    current = []

    for word in words:
        current.append(word)
        if len(current) >= chunk_size:
            chunks.append(" ".join(current))
            current = []

    if current:
        chunks.append(" ".join(current))

    return chunks


def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot / (norm_a * norm_b)


def build_chunk_index(client: OpenAI):
    documents = load_documents()
    chunk_index = []

    for doc in documents:
        chunks = chunk_text(doc["text"], chunk_size=120)
        for chunk in chunks:
            embedding = client.embeddings.create(
                model=EMBEDDING_MODEL,
                input=chunk
            ).data[0].embedding

            chunk_index.append({
                "source": doc["source"],
                "text": chunk,
                "embedding": embedding
            })

    return chunk_index


def retrieve_relevant_chunks(client: OpenAI, chunk_index, query, top_k=3):
    if not chunk_index:
        return []

    query_embedding = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=query
    ).data[0].embedding

    scored = []
    for item in chunk_index:
        score = cosine_similarity(query_embedding, item["embedding"])
        scored.append({
            "source": item["source"],
            "text": item["text"],
            "score": score
        })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]


def format_context(chunks):
    if not chunks:
        return "No retrieved context."

    parts = []
    for i, chunk in enumerate(chunks, start=1):
        parts.append(
            f"Source {i}: {chunk['source']}\n"
            f"Context: {chunk['text']}"
        )
    return "\n\n".join(parts)