
from fastapi import FastAPI, UploadFile, File, HTTPException
from backend.schemes_data import SCHEMES, SCHEME_CATEGORIES
from backend.ai_engine import (
    generate_haqpath_answer,
    generate_document_answer
)
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pypdf import PdfReader
from backend.vector_store import (
    store_chunks,
    search_chunks,
    store_haqpath_chunks,
    search_haqpath_chunks
)
import io


class EligibilityProfile(BaseModel):
    age: int
    state: str
    area: str
    occupation: str
    income: int
    category: str = ""

    # Optional scheme-specific information
    owns_pucca_house: str = ""
    previous_housing_benefit: str = ""


app = FastAPI(
    title="CampusDocs AI",
    description="AI-powered PDF document assistant",
    version="1.0.0"
)
@app.get("/haqpath/schemes")
def get_schemes():
    return {
        "total": len(SCHEMES),
        "schemes": SCHEMES
    }


@app.get("/haqpath/categories")
def get_scheme_categories():
    return {
        "categories": SCHEME_CATEGORIES
    }

@app.post("/haqpath/check-eligibility")
def check_eligibility(profile: EligibilityProfile):

    scheme = next(
        (item for item in SCHEMES if item["id"] == "PMAY-U-2.0"),
        None
    )

    if not scheme:
        return {"results": []}

    reasons = []
    status = "Needs more information"
    if profile.income <= 300000:
        income_category = "EWS"
    elif profile.income <= 600000:
        income_category = "LIG"
    else:
        income_category = "MIG"

    if profile.area != "Urban":
        status = "Not matched"
        reasons.append("This scheme is intended for urban households.")

    elif profile.owns_pucca_house == "Yes":
        status = "Not matched"
        reasons.append(
            "The scheme guidelines require the beneficiary family "
            "not to own a pucca house anywhere in India."
        )

    elif profile.previous_housing_benefit == "Yes":
        status = "Not matched"
        reasons.append(
            "Your family reported receiving a government housing benefit. "
            "The applicable scheme guidelines restrict repeat benefits."
        )

    elif profile.previous_housing_benefit == "Not sure":
        status = "Needs more information"
        reasons.append(
            "Please verify whether your family received a government "
            "housing scheme benefit during the last 20 years."
        )
    elif not profile.owns_pucca_house or not profile.previous_housing_benefit:
        status = "Needs more information"
        reasons.append(
            "Please answer the additional housing questions "
            "to complete the eligibility assessment."
        )
        

    elif profile.income > 900000:
        status = "Not matched"
        reasons.append(
            "The reported annual family income exceeds "
            "the PMAY-U 2.0 maximum income limit of ₹9 lakh."
        )

    else:
        status = "Potentially relevant"
        reasons.append("Your selected residence area matches the scheme.")
        reasons.append(
            "You reported that your family does not own a pucca house."
        )
        reasons.append(
            f"Based on your reported annual family income, "
            f"your income segment is {income_category}."
        )
        reasons.append(
            "Your reported income is within the maximum annual "
            "income ceiling of ₹9 lakh. State-specific EWS "
            "thresholds may vary."
        )

    return {
        "results": [
            {
                "scheme_id": scheme["id"],
                "scheme_name": scheme["name"],
                "status": status,
                "reasons": reasons,
                "official_url": scheme["official_url"],
                "disclaimer": (
                    "This is a preliminary assessment, not an official "
                    "eligibility decision. Other scheme conditions apply."
                )
            }
        ]
    }

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SearchRequest(BaseModel):
    question: str
    top_k: int = 3
class HaqPathSearchRequest(BaseModel):
    question: str
    top_k: int = 5

@app.get("/")
def home():
    return {"message": "Welcome to CampusDocs AI"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


def split_text(text, chunk_size=1000, overlap=200):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return chunks


@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    contents = await file.read()

    try:
        pdf = PdfReader(io.BytesIO(contents))

        text = ""

        for page in pdf.pages:
            text += page.extract_text() or ""

        chunks = split_text(text)

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No readable text found in this PDF"
            )

        stored_count = store_chunks(chunks, file.filename)

        return {
            "filename": file.filename,
            "total_pages": len(pdf.pages),
            "total_chunks": len(chunks),
            "stored_chunks": stored_count,
            "message": "PDF successfully stored"
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@app.post("/search")
def search_documents(request: SearchRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        results = search_chunks(
            request.question,
            top_k=request.top_k
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        matches = []

        for document, metadata, distance in zip(
            documents, metadatas, distances
        ):
            matches.append({
                "text": document,
                "filename": metadata.get("filename"),
                "chunk_number": metadata.get("chunk_number"),
                "distance": distance
            })

        return {
            "question": request.question,
            "results": matches
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    
@app.post("/haqpath/upload-scheme")
async def upload_scheme(
    file: UploadFile = File(...),
    scheme_name: str = "Unknown Scheme",
    source_url: str = ""
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    contents = await file.read()

    try:
        pdf = PdfReader(io.BytesIO(contents))

        text = ""

        for page in pdf.pages:
            text += page.extract_text() or ""

        chunks = split_text(text)

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No readable text found in PDF"
            )

        stored_count = store_haqpath_chunks(
            chunks,
            file.filename,
            scheme_name,
            source_url
        )

        return {
            "scheme_name": scheme_name,
            "filename": file.filename,
            "total_pages": len(pdf.pages),
            "stored_chunks": stored_count,
            "message": "Scheme successfully added to HaqPath"
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    
@app.post("/haqpath/search")
def search_haqpath(request: HaqPathSearchRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        results = search_haqpath_chunks(
            request.question,
            top_k=request.top_k
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        matches = []

        for document, metadata in zip(documents, metadatas):
            matches.append({
                "content": document,
                "scheme_name": metadata.get("scheme_name"),
                "filename": metadata.get("filename"),
                "source_url": metadata.get("source_url"),
                "chunk_number": metadata.get("chunk_number")
            })

        return {
            "question": request.question,
            "total_results": len(matches),
            "matches": matches
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    
@app.post("/haqpath/ask")
def ask_haqpath(request: HaqPathSearchRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        results = search_haqpath_chunks(
            request.question,
            top_k=request.top_k
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        matches = []

        for document, metadata in zip(documents, metadatas):
            matches.append({
                "content": document,
                "scheme_name": metadata.get("scheme_name"),
                "filename": metadata.get("filename"),
                "source_url": metadata.get("source_url"),
                "chunk_number": metadata.get("chunk_number")
            })

        if not matches:
            return {
                "answer": "I couldn't find relevant information in the available scheme documents.",
                "sources": []
            }

        answer = generate_haqpath_answer(
            request.question,
            matches
        )
        sources = []
        seen_sources = set()

        for match in matches:
            source_key = (
    match.get("scheme_name"),
    match.get("source_url")
)

            if source_key not in seen_sources:
                seen_sources.add(source_key)
                sources.append({
                    "scheme_name": match.get("scheme_name"),
                    "filename": match.get("filename"),
                    "source_url": match.get("source_url")
                })

        return {
            "question": request.question,
            "answer": answer,
            "sources": sources
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    
@app.post("/haqpath/find-schemes")
def find_schemes(profile: EligibilityProfile):

    query = f"""
    Find government schemes relevant to this citizen.
    Age: {profile.age}
    State: {profile.state}
    Area: {profile.area}
    Occupation: {profile.occupation}
    Annual family income: {profile.income} rupees
    Social category: {profile.category}

    Explain relevant schemes, eligibility, benefits,
    exclusions and official application sources.
    Mention missing information. Do not assume eligibility.
    """

    try:
        results = search_haqpath_chunks(query, top_k=10)

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        matches = []

        for document, metadata in zip(documents, metadatas):
            matches.append({
                "content": document,
                "scheme_name": metadata.get("scheme_name"),
                "filename": metadata.get("filename"),
                "source_url": metadata.get("source_url")
            })

        if not matches:
            return {
                "answer": "No relevant verified scheme documents were found.",
                "sources": []
            }

        answer = generate_haqpath_answer(query, matches)
        eligibility = check_eligibility(profile)

        follow_up_questions = []

        for match in matches:
            scheme_name = (match.get("scheme_name") or "").lower()

            if "awas" in scheme_name or "pmay" in scheme_name:

                follow_up_questions = [
                    {
                        "id": "owns_pucca_house",
                        "question": "Does your family own a pucca house anywhere in India?",
                        "options": ["Yes", "No"]
                    },
                    {
                        "id": "previous_housing_benefit",
                        "question": "Has your family received a government housing scheme benefit in the last 20 years?",
                        "options": ["Yes", "No", "Not sure"]
                    }
                ]
                break


        sources = list({
            match["source_url"]: {
                "scheme_name": match["scheme_name"],
                "filename": match["filename"],
                "source_url": match["source_url"]
            }
            for match in matches
            if match["source_url"]
        }.values())

        return {
            "answer": answer,
            "sources": sources,
            "follow_up_questions": follow_up_questions,
            "results": eligibility["results"]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    
@app.post("/ask-document")
def ask_document(request: SearchRequest):
    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        results = search_chunks(
            request.question,
            top_k=request.top_k
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        matches = []

        for document, metadata in zip(documents, metadatas):
            matches.append({
                "text": document,
                "filename": metadata.get("filename")
            })

        if not matches:
            return {
                "answer": "I couldn't find relevant information in your uploaded documents.",
                "sources": []
            }

        answer = generate_document_answer(
            request.question,
            matches
        )

        return {
            "question": request.question,
            "answer": answer,
            "sources": list({
                match["filename"] for match in matches
            })
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))




