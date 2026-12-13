
from pathlib import Path
import json

import chromadb
from fastembed import TextEmbedding


# Lightweight embedding model
model = TextEmbedding(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "chroma_db"
DB_PATH.mkdir(parents=True, exist_ok=True)

client = chromadb.PersistentClient(path=str(DB_PATH))

collection = client.get_or_create_collection(
    name="campus_documents"
)

haqpath_collection = client.get_or_create_collection(
    name="haqpath_knowledge"
)


def generate_embeddings(texts):
    return [item.tolist() for item in model.embed(texts)]


def load_haqpath_knowledge():
    if haqpath_collection.count() > 0:
        return

    json_path = BASE_DIR / "haqpath_knowledge.json"

    if not json_path.exists():
        print("HaqPath knowledge JSON not found.")
        return

    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    for start in range(0, len(data), 32):
        batch = data[start:start + 32]
        documents = [item["document"] for item in batch]

        embeddings = generate_embeddings(documents)

        haqpath_collection.upsert(
            ids=[item["id"] for item in batch],
            documents=documents,
            embeddings=embeddings,
            metadatas=[item["metadata"] for item in batch]
        )

    print("HaqPath chunks loaded:", haqpath_collection.count())


# Load public scheme knowledge on startup
load_haqpath_knowledge()


def store_chunks(chunks, filename):
    if not chunks:
        return 0

    embeddings = generate_embeddings(chunks)
    ids = [f"{filename}_{i}" for i in range(len(chunks))]

    metadatas = [
        {"filename": filename, "chunk_number": i}
        for i in range(len(chunks))
    ]

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)


def search_chunks(query, top_k=3):
    return collection.query(
        query_embeddings=generate_embeddings([query]),
        n_results=min(top_k, collection.count())
    )


def store_haqpath_chunks(chunks, filename, scheme_name, source_url=""):
    if not chunks:
        return 0

    embeddings = generate_embeddings(chunks)
    ids = [f"haqpath_{filename}_{i}" for i in range(len(chunks))]

    metadatas = [
        {
            "filename": filename,
            "scheme_name": scheme_name,
            "source_url": source_url,
            "chunk_number": i
        }
        for i in range(len(chunks))
    ]

    haqpath_collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)


def search_haqpath_chunks(query, top_k=5):
    count = haqpath_collection.count()

    if count == 0:
        return {"ids": [[]], "documents": [[]], "metadatas": [[]]}

    return haqpath_collection.query(
        query_embeddings=generate_embeddings([query]),
        n_results=min(top_k, count)
    )
