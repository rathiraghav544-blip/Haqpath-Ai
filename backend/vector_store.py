
from pathlib import Path
from collections import Counter
import json
import math
import re
import uuid

BASE_DIR = Path(__file__).resolve().parent

# Separate stores:
# User PDFs and government scheme knowledge never mix.
campus_documents = []
haqpath_documents = []


def tokenize(text):
    return re.findall(r"\w+", text.lower())


# ---------------------------------------------------------
# LOAD GOVERNMENT SCHEME KNOWLEDGE
# ---------------------------------------------------------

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


# ---------------------------------------------------------
# BM25 SEARCH ENGINE
# ---------------------------------------------------------

def search_documents(query, documents, top_k=5):

    if not documents:
        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    query_tokens = tokenize(query)

    if not query_tokens:
        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    tokenized_docs = [
        tokenize(item["document"]) for item in documents
    ]

    total_docs = len(documents)

    avg_length = (
        sum(map(len, tokenized_docs)) / total_docs
    )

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

            idf = math.log(
                1 + (total_docs - df + 0.5) / (df + 0.5)
            )

            k1 = 1.5
            b = 0.75

            denominator = tf + k1 * (
                1 - b + b * doc_length / max(avg_length, 1)
            )

            score += (
                idf * (tf * (k1 + 1)) / denominator
            )

        if score > 0:
            scored_results.append((score, index))

    scored_results.sort(reverse=True)

    selected = scored_results[:max(1, top_k)]

    return {
        "documents": [[
            documents[index]["document"]
            for _, index in selected
        ]],
        "metadatas": [[
            documents[index]["metadata"]
            for _, index in selected
        ]],
        "distances": [[
            1 / (1 + score)
            for score, _ in selected
        ]]
    }


# ---------------------------------------------------------
# USER PDF STORAGE
# ---------------------------------------------------------

def store_chunks(chunks, filename, session_id):

    if not session_id:
        raise ValueError("Session ID is required.")

    document_id = str(uuid.uuid4())

    for index, chunk in enumerate(chunks):

        campus_documents.append({
            "id": f"{document_id}_{index}",
            "document": chunk,
            "metadata": {
                "filename": filename,
                "chunk_number": index,
                "session_id": session_id,
                "document_id": document_id
            }
        })

    print(
        f"Stored {len(chunks)} chunks from {filename}"
        f" for session {session_id}"
    )
    debug_document_sessions()

    return len(chunks)


# ---------------------------------------------------------
# USER PDF SEARCH
# ---------------------------------------------------------

def search_chunks(query, session_id, top_k=5):
    debug_document_sessions()

    if not session_id:
        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    # STRICT SESSION FILTERING
    user_documents = [
        item for item in campus_documents
        if item["metadata"].get("session_id") == session_id
    ]

    if not user_documents:
        print("No PDFs found for this session.")

        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    # Group chunks by individual uploaded PDF
    grouped_documents = {}

    for item in user_documents:

        document_id = item["metadata"].get("document_id")

        # Fallback for older stored chunks
        if not document_id:
            document_id = item["metadata"].get("filename")

        grouped_documents.setdefault(
            document_id, []
        ).append(item)

    print("\n========== SUVIDHA DOCUMENT DEBUG ==========")
    print("SEARCHING SESSION:", session_id)
    print("TOTAL STORED CHUNKS:", len(campus_documents))
    print("ALL STORED SESSION IDS:", [
        item["metadata"].get("session_id")
        for item in campus_documents
    ])
    print("Session ID:", session_id)
    print("Total session chunks:", len(user_documents))
    print("Uploaded PDFs:", len(grouped_documents))

    all_results = []
    best_per_document = []

    # Search each PDF independently
    for document_id, file_documents in grouped_documents.items():

        filename = file_documents[0]["metadata"].get(
            "filename", "Unknown"
        )

        results = search_documents(
            query,
            file_documents,
            top_k
        )

        file_matches = []

        for document, metadata, distance in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):

            match = {
                "document": document,
                "metadata": metadata,
                "distance": distance
            }

            file_matches.append(match)
            all_results.append(match)

        print(
            filename,
            "=>",
            len(file_documents),
            "stored chunks,",
            len(file_matches),
            "matching chunks"
        )

        if file_matches:
            file_matches.sort(
                key=lambda item: item["distance"]
            )

            # Keep the best matching chunk from this PDF
            best_per_document.append(file_matches[0])

    # Give each relevant PDF representation in the results
    selected = list(best_per_document)

    selected_ids = {
        id(item) for item in selected
    }

    remaining = [
        item for item in all_results
        if id(item) not in selected_ids
    ]

    remaining.sort(
        key=lambda item: item["distance"]
    )

    selected.extend(
        remaining[:max(0, top_k - len(selected))]
    )

    # Keep the best results within the requested limit
    selected = selected[:max(1, top_k)]

    print("Selected source files:", list({
        item["metadata"].get("filename")
        for item in selected
    }))
    print("============================================\n")

    return {
        "documents": [[
            item["document"] for item in selected
        ]],
        "metadatas": [[
            item["metadata"] for item in selected
        ]],
        "distances": [[
            item["distance"] for item in selected
        ]]
    }


# ---------------------------------------------------------
# GOVERNMENT SCHEME DOCUMENT STORAGE
# ---------------------------------------------------------

def store_haqpath_chunks(
    chunks,
    filename,
    scheme_name,
    source_url
):

    for index, chunk in enumerate(chunks):

        haqpath_documents.append({
            "id": f"{filename}_{index}",
            "document": chunk,
            "metadata": {
                "filename": filename,
                "scheme_name": scheme_name,
                "source_url": source_url,
                "chunk_number": index
            }
        })

    return len(chunks)


# ---------------------------------------------------------
# GOVERNMENT SCHEME SEARCH
# ---------------------------------------------------------

def search_haqpath_chunks(query, top_k=5):

    return search_documents(
        query,
        haqpath_documents,
        top_k
    )


# ---------------------------------------------------------
# INITIALIZE
# ---------------------------------------------------------

def load_chunks():
    load_haqpath_knowledge()


load_chunks()
def debug_document_sessions():
    print("\n========== SUVIDHA STORAGE STATUS ==========")

    sessions = {}

    for item in campus_documents:
        session_id = item.get("metadata", {}).get("session_id")
        filename = item.get("metadata", {}).get("filename")

        sessions.setdefault(session_id, {})

        sessions[session_id][filename] = (
            sessions[session_id].get(filename, 0) + 1
        )

    print(json.dumps(sessions, indent=2))
    print("============================================\n")
def get_session_files(session_id):
    files = {}

    for item in campus_documents:
        metadata = item.get("metadata", {})

        if metadata.get("session_id") == session_id:
            filename = metadata.get("filename", "Unknown")
            files[filename] = files.get(filename, 0) + 1

    return files
def clear_session(session_id):
    if not session_id:
        raise ValueError("Session ID is required.")

    files_before = get_session_files(session_id)

    chunks_before = sum(files_before.values())

    campus_documents[:] = [
        item for item in campus_documents
        if item.get("metadata", {}).get("session_id") != session_id
    ]

    print(f"Cleared session: {session_id}")
    print(f"Deleted chunks: {chunks_before}")

    return {
        "session_id": session_id,
        "deleted_files": len(files_before),
        "deleted_chunks": chunks_before,
        "message": "Session documents cleared successfully."
    }