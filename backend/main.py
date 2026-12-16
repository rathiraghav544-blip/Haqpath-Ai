
from fastapi import FastAPI, UploadFile, File, HTTPException
from backend.schemes_data import SCHEMES, SCHEME_CATEGORIES
import zipfile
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
import re
from difflib import SequenceMatcher



class EligibilityProfile(BaseModel):
    age: int
    state: str
    area: str
    occupation: str
    income: int
    category: str = ""
    education_level: str = ""
    above_80th_percentile: str = "Not sure"
    regular_degree_course: str = "Not sure"
    receiving_other_scholarship: str = "Not sure"
    dropped_after_class12: str = "Not sure"
    course: str = ""
    institution_type: str = ""
    academic_status: str = ""
    pmjay_beneficiary_status: str = "Not sure"

    # PMAY-specific information
    owns_pucca_house: str = ""
    previous_housing_benefit: str = ""

    # PM-KISAN-specific information
    has_cultivable_land: str = "Not sure"
    institutional_landholder: str = "Not sure"
    land_acquired_after_cutoff: str = "Not sure"
    family_has_exclusion_category: str = "Not sure"
    language: str = "English"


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

    results = []

    for scheme in SCHEMES:

        eligibility = scheme.get("eligibility", {})
        rules = eligibility.get("rules", [])

        reasons = []
        status = "Potentially relevant"

        for rule in rules:

            field = rule.get("field")
            operator = rule.get("operator")
            actual_value = getattr(profile, field, None)

            # Missing information
            if actual_value is None or actual_value == "" or actual_value == "Not sure":
                status = "Needs more information"
                reasons.append(f"Please confirm: {field}")
                continue

            # Equals condition
            if operator == "equals":

                if actual_value != rule.get("value"):

                    if actual_value in rule.get("missing_values", []):
                        status = "Needs more information"
                        reasons.append(f"Please confirm: {field}")

                    else:
                        status = "Not matched"
                        reasons.append(rule.get(
                            "failure_reason",
                            f"{field} does not meet the requirement."
                        ))
                        break

            # Numeric range condition
            elif operator == "range":

                try:
                    value = float(actual_value)
                    minimum = float(rule["min"])
                    maximum = float(rule["max"])

                    if value < minimum or value > maximum:
                        status = "Not matched"
                        reasons.append(rule.get(
                            "failure_reason",
                            f"{field} is outside the allowed range."
                        ))
                        break

                except (ValueError, TypeError, KeyError):
                    status = "Needs more information"
                    reasons.append(f"Invalid information: {field}")

        # Income category
        income_category = None
        income = getattr(profile, "income", None)

        if income is not None:
            for band in eligibility.get("income_bands", []):
                if band["min"] <= income <= band["max"]:
                    income_category = band["name"]
                    break

        if income_category:
            reasons.append(f"Income category: {income_category}")

        if status == "Potentially relevant":
            reasons.insert(0, "All configured eligibility checks passed.")

        results.append({
            "scheme_id": scheme["id"],
            "scheme_name": scheme["name"],
            "status": status,
            "reasons": reasons,
            "official_url": scheme.get("official_url", ""),
            "disclaimer": (
                "Preliminary assessment only. "
                "Final eligibility depends on official verification."
            )
        })

    return {"results": results}


app.add_middleware(
    CORSMiddleware,
    
allow_origins=[
    "http://localhost:5173",
    "https://haqpath-epxfdi6vn-rj-team6.vercel.app",
    "https://haqpath-mauve.vercel.app",
    "https://haqpath-ai.vercel.app"
],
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
    language: str = "English"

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
            matches,
            request.language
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
        Education level: {profile.education_level}
    Current class/course: {profile.course}
    Institution type: {profile.institution_type}
    Academic status: {profile.academic_status}

    Existing pucca house: {profile.owns_pucca_house}
    Previous housing benefit: {profile.previous_housing_benefit}

    Cultivable land: {profile.has_cultivable_land}
    Institutional landholder: {profile.institutional_landholder}
    PM-KISAN exclusion category: {profile.family_has_exclusion_category}
    PM-JAY beneficiary status: {profile.pmjay_beneficiary_status}

    Explain relevant schemes, eligibility, benefits,
    exclusions and official application sources.
    Mention missing information. Do not assume eligibility.
    """

    try:
        # 1. Retrieve documents using RAG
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

        # 2. Generate AI explanation if documents exist
        if matches:
           answer = generate_haqpath_answer(
    query,
    matches
)
        else:
            answer = "No relevant scheme documents were found in the document database. Eligibility assessments below are based on configured scheme rules only."

        # 3. Run eligibility checks independently of RAG
        eligibility = check_eligibility(profile)
        relevant_results = eligibility.get("results", [])

        # 4. Scheme-specific follow-up questions
        follow_up_questions = []

        pmay_found = any(
            "PMAY" in item["scheme_id"].upper()
            or "AWAS" in item["scheme_name"].upper()
            for item in relevant_results
        )

        if pmay_found:

            if profile.owns_pucca_house not in ["Yes", "No"]:
                follow_up_questions.append({
                    "id": "owns_pucca_house",
                    "question": "Does your family own a pucca house anywhere in India?",
                    "options": ["Yes", "No"]
                })

            if profile.previous_housing_benefit not in ["Yes", "No"]:
                follow_up_questions.append({
                    "id": "previous_housing_benefit",
                    "question": "Has your family received a government housing scheme benefit in the last 20 years?",
                    "options": ["Yes", "No", "Not sure"]
                })

        # 5. Remove duplicate sources
        sources = []
        seen_sources = set()

        for match in matches:
            source_url = match.get("source_url")

            if source_url and source_url not in seen_sources:
                seen_sources.add(source_url)

                sources.append({
                    "scheme_name": match.get("scheme_name"),
                    "filename": match.get("filename"),
                    "source_url": source_url
                })

        # 6. Return all configured eligibility results
        return {
            "answer": answer,
            "sources": sources,
            "follow_up_questions": follow_up_questions,
            "results": relevant_results
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to find schemes: {str(e)}"
        )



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
    
from typing import Annotated


@app.post("/haqpath/upload-schemes-bulk")
async def upload_schemes_bulk(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".zip"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a ZIP file containing PDFs."
        )

    contents = await file.read()

    try:
        uploaded = []
        failed = []

        with zipfile.ZipFile(io.BytesIO(contents)) as archive:

            for filename in archive.namelist():

                if filename.endswith("/"):
                    continue

                if not filename.lower().endswith(".pdf"):
                    continue

                try:
                    pdf_data = archive.read(filename)
                    pdf = PdfReader(io.BytesIO(pdf_data))

                    text = ""

                    for page in pdf.pages:
                        text += page.extract_text() or ""

                    chunks = split_text(text)

                    if not chunks:
                        failed.append({
                            "filename": filename,
                            "error": "No readable text found"
                        })
                        continue

                    scheme_name = (
                        filename.rsplit("/", 1)[-1]
                        .rsplit(".", 1)[0]
                        .replace("_", " ")
                        .replace("-", " ")
                    )

                    stored_count = store_haqpath_chunks(
                        chunks,
                        filename,
                        scheme_name,
                        ""
                    )

                    uploaded.append({
                        "scheme_name": scheme_name,
                        "filename": filename,
                        "pages": len(pdf.pages),
                        "stored_chunks": stored_count
                    })

                except Exception as e:
                    failed.append({
                        "filename": filename,
                        "error": str(e)
                    })

        return {
            "uploaded_count": len(uploaded),
            "failed_count": len(failed),
            "uploaded": uploaded,
            "failed": failed
        }

    except zipfile.BadZipFile:
        raise HTTPException(
            status_code=400,
            detail="Invalid ZIP file."
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "uploaded_count": len(uploaded),
        "failed_count": len(failed),
        "uploaded": uploaded,
        "failed": failed
    }





