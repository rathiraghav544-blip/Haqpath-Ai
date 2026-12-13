
from pathlib import Path
from collections import Counter
import json
import math
import re

BASE_DIR = Path(__file__).resolve().parent

campus_documents = []
haqpath_documents = []


def tokenize(text):
    return re.findall(r"\w+", text.lower())


def load_haqpath_knowledge():
    json_path = BASE_DIR / "haqpath_knowledge.json"

    if not json_path.exists():
        print("HaqPath knowledge file not found.")
        return

    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    haqpath_documents.clear()

    for item in data:
        haqpath_documents.append({
            "id": item["id"],
            "document": item["document"],
            "metadata": item.get("metadata", {})
        })

    print("HaqPath chunks loaded:", len(haqpath_documents))


def search_documents(query, documents, top_k):
    if not documents:
        return {"documents": [[]], "metadatas": [[]], "distances": [[]]}

    query_tokens = tokenize(query)

    if not query_tokens:
        return {"documents": [[]], "metadatas": [[]], "distances": [[]]}

    tokenized_docs = [
        tokenize(item["document"]) for item in documents
    ]

    total_docs = len(documents)
    avg_length = sum(map(len, tokenized_docs)) / total_docs

    document_frequency = Counter()
    for tokens in tokenized_docs:
        document_frequency.update(set(tokens))

    scored_results = []

    for index, tokens in enumerate(tokenized_docs):
        frequencies = Counter(tokens)
        doc_length = len(tokens)
        score = 0.0

        for term in query_tokens:
            tf = frequencies[term]
            if tf == 0:
                continue

            df = document_frequency[term]
            idf = math.log(1 + (total_docs - df + 0.5) / (df + 0.5))

            k1 = 1.5
            b = 0.75

            denominator = tf + k1 * (
                1 - b + b * doc_length / max(avg_length, 1)
            )

            score += idf * (tf * (k1 + 1)) / denominator

        if score > 0:
            scored_results.append((score, index))

    scored_results.sort(reverse=True)
    selected = scored_results[:max(1, top_k)]

    return {
        "documents": [[documents[i]["document"] for _, i in selected]],
        "metadatas": [[documents[i]["metadata"] for _, i in selected]],
        "distances": [[1 / (1 + score) for score, _ in selected]]
    }


def load_chunks():
    load_haqpath_knowledge()


load_chunks()


def store_chunks(chunks, filename):
    for i, chunk in enumerate(chunks):
        campus_documents.append({
            "id": f"{filename}_{i}",
            "document": chunk,
            "metadata": {
                "filename": filename,
                "chunk_number": i
            }
        })
    return len(chunks)


def search_chunks(query, top_k=3):
    return search_documents(query, campus_documents, top_k)


def store_haqpath_chunks(chunks, filename, scheme_name, source_url=""):
    for i, chunk in enumerate(chunks):
        haqpath_documents.append({
            "id": f"haqpath_{filename}_{i}",
            "document": chunk,
            "metadata": {
                "filename": filename,
                "scheme_name": scheme_name,
                "source_url": source_url,
                "chunk_number": i
            }
        })
    return len(chunks)


def search_haqpath_chunks(query, top_k=5):
    return search_documents(query, haqpath_documents, top_k)
