
import chromadb
from sentence_transformers import SentenceTransformer


# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


# Create local ChromaDB storage
client = chromadb.PersistentClient(
    path="./data/chroma_db"
)


# Create or connect to collection
collection = client.get_or_create_collection(
    name="campus_documents"
)


def store_chunks(chunks, filename):

    if not chunks:
        return 0

    embeddings = model.encode(chunks).tolist()

    ids = [
        f"{filename}_{i}"
        for i in range(len(chunks))
    ]

    metadatas = [
        {
            "filename": filename,
            "chunk_number": i
        }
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

    query_embedding = model.encode(
        [query]
    ).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k
    )

    return results

# ==========================================
# HAQPATH AI - SEPARATE KNOWLEDGE BASE
# ==========================================

haqpath_collection = client.get_or_create_collection(
    name="haqpath_knowledge"
)


def store_haqpath_chunks(chunks, filename, scheme_name, source_url=""):
    if not chunks:
        return 0

    embeddings = model.encode(chunks).tolist()

    ids = [
        f"haqpath_{filename}_{i}"
        for i in range(len(chunks))
    ]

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
    query_embedding = model.encode([query]).tolist()

    results = haqpath_collection.query(
        query_embeddings=query_embedding,
        n_results=top_k
    )

    return results

