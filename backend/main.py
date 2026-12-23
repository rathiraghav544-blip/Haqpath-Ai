
import io
import re
import zipfile
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pypdf import PdfReader
from starlette.concurrency import run_in_threadpool

from .schemes_data import SCHEMES, SCHEME_CATEGORIES
from .ai_engine import (
    generate_haqpath_answer,
    generate_document_answer
)
from .vector_store import (
    store_chunks,
    search_chunks,
    clear_session,
    store_haqpath_chunks,
    search_haqpath_chunks
)

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MAX_PDF_SIZE = 15 * 1024 * 1024  # 15 MB
MAX_PDF_PAGES = 300
MAX_TOP_K = 20

app = FastAPI(
    title="Suvidha AI",
    description="Government scheme discovery and private-session PDF assistant",
    version="2.0.0"
)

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
    allow_headers=["*"]
)


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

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

    # PMAY information
    owns_pucca_house: str = ""
    previous_housing_benefit: str = ""

    # PM-KISAN information
    has_cultivable_land: str = "Not sure"
    institutional_landholder: str = "Not sure"
    land_acquired_after_cutoff: str = "Not sure"
    family_has_exclusion_category: str = "Not sure"

    language: str = "English"


class SearchRequest(BaseModel):
    question: str = Field(min_length=1, max_length=5000)
    session_id: str = Field(min_length=16, max_length=128)
    top_k: int = Field(default=5, ge=1, le=MAX_TOP_K)


class HaqPathSearchRequest(BaseModel):
    question: str = Field(min_length=1, max_length=5000)
    top_k: int = Field(default=5, ge=1, le=MAX_TOP_K)
    language: str = "English"


# --------------------------------------------------
# COMMON HELPERS
# --------------------------------------------------

def split_text(text, chunk_size=1000, overlap=200):
    """Split extracted PDF text into overlapping chunks."""

    if not text or not text.strip():
        return []

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid text chunk configuration.")

    text = re.sub(r"\s+", " ", text).strip()

    chunks = []
    start = 0
    step = chunk_size - overlap

    while start < len(text):
        chunk = text[start:start + chunk_size].strip()

        if chunk:
            chunks.append(chunk)

        start += step

    return chunks


async def read_upload_safely(file: UploadFile):
    """Read an uploaded file while enforcing a size limit."""

    contents = await file.read(MAX_PDF_SIZE + 1)

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    if len(contents) > MAX_PDF_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File is too large. Maximum allowed size is 15 MB."
        )

    return contents


def extract_pdf_text(contents):
    """Extract readable text from a PDF."""

    try:
        pdf = PdfReader(io.BytesIO(contents), strict=False)

        if pdf.is_encrypted:
            try:
                decrypted = pdf.decrypt("")

                if not decrypted:
                    raise HTTPException(
                        status_code=400,
                        detail="Password-protected PDFs are not supported."
                    )

            except HTTPException:
                raise
            except Exception:
                raise HTTPException(
                    status_code=400,
                    detail="Unable to open this protected PDF."
                )

        if len(pdf.pages) > MAX_PDF_PAGES:
            raise HTTPException(
                status_code=413,
                detail="PDF contains too many pages. Maximum allowed is 300."
            )

        extracted_text = []

        for page in pdf.pages:
            extracted_text.append(page.extract_text() or "")

        full_text = "\n".join(extracted_text)

        return full_text, len(pdf.pages)

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read this PDF. Please upload a valid PDF file."
        )


def validate_pdf_filename(filename):
    if not filename or not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    # Prevent directory paths from being stored as filenames.
    return Path(filename).name


def unique_sources(matches):
    """Return unique document sources in their original order."""

    sources = []
    seen = set()

    for match in matches:
        filename = match.get("filename")

        if filename and filename not in seen:
            seen.add(filename)
            sources.append(filename)

    return sources


# --------------------------------------------------
# BASIC ROUTES
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to Suvidha AI",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# --------------------------------------------------
# GOVERNMENT SCHEME ROUTES
# --------------------------------------------------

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

            # Missing or uncertain information
            if (
                actual_value is None
                or actual_value == ""
                or actual_value == "Not sure"
            ):
                status = "Needs more information"
                reasons.append(f"Please confirm: {field}")
                continue

            # Equality check
            if operator == "equals":

                if actual_value != rule.get("value"):

                    if actual_value in rule.get("missing_values", []):
                        status = "Needs more information"
                        reasons.append(f"Please confirm: {field}")

                    else:
                        status = "Not matched"
                        reasons.append(
                            rule.get(
                                "failure_reason",
                                f"{field} does not meet the requirement."
                            )
                        )
                        break

            # Numeric range check
            elif operator == "range":

                try:
                    value = float(actual_value)
                    minimum = float(rule["min"])
                    maximum = float(rule["max"])

                    if value < minimum or value > maximum:
                        status = "Not matched"
                        reasons.append(
                            rule.get(
                                "failure_reason",
                                f"{field} is outside the allowed range."
                            )
                        )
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
            reasons.insert(
                0,
                "All configured eligibility checks passed."
            )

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
        # Retrieve scheme knowledge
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

        # Generate scheme explanation
        if matches:
            answer = generate_haqpath_answer(
                query,
                matches
            )
        else:
            answer = (
                "No relevant scheme documents were found in the "
                "document database. Eligibility assessments below "
                "are based on configured scheme rules only."
            )

        # Run configured eligibility checks
        eligibility = check_eligibility(profile)
        relevant_results = eligibility.get("results", [])

        # Scheme-specific follow-up questions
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
                    "question": (
                        "Does your family own a pucca house anywhere in India?"
                    ),
                    "options": ["Yes", "No"]
                })

            if profile.previous_housing_benefit not in ["Yes", "No"]:
                follow_up_questions.append({
                    "id": "previous_housing_benefit",
                    "question": (
                        "Has your family received a government housing "
                        "scheme benefit in the last 20 years?"
                    ),
                    "options": ["Yes", "No", "Not sure"]
                })

        # Unique source URLs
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


# --------------------------------------------------
# PRIVATE SESSION PDF ASSISTANT
# --------------------------------------------------

@app.post("/upload-pdf")
async def upload_pdf(
    file: UploadFile = File(...),
    session_id: str = Form(..., min_length=16, max_length=128)
):

    try:
        filename = validate_pdf_filename(file.filename)

        contents = await read_upload_safely(file)

        text, total_pages = await run_in_threadpool(
            extract_pdf_text, contents
        )

        chunks = await run_in_threadpool(
            split_text, text
        )
        if not chunks:
            raise HTTPException(
                status_code=400,
                detail=(
                    "No readable text was found in this PDF. "
                    "Scanned PDFs may require OCR."
                )
            )

        stored_count = store_chunks(
            chunks,
            filename,
            session_id
        )

        return {
            "filename": filename,
            "total_pages": total_pages,
            "total_chunks": len(chunks),
            "stored_chunks": stored_count,
            "message": "PDF successfully uploaded to your session."
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="PDF upload failed. Please try again."
        )

    finally:
        await file.close()


@app.post("/search")
def search_documents(request: SearchRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        results = search_chunks(
            request.question,
            session_id=request.session_id,
            top_k=request.top_k
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        matches = []

        for document, metadata, distance in zip(
            documents,
            metadatas,
            distances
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

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Document search failed. Please try again."
        )



@app.post("/ask-document")
def ask_document(request: SearchRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        import re

        results = search_chunks(
            request.question,
            session_id=request.session_id,
            top_k=request.top_k
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        matches = []

        for document, metadata in zip(documents, metadatas):
            if not document or not document.strip():
                continue

            matches.append({
                "text": document,
                "filename": metadata.get("filename")
            })

        if not matches:
            return {
                "question": request.question,
                "answer": (
                    "I couldn't find relevant information "
                    "in your uploaded documents."
                ),
                "sources": []
            }

        language = getattr(request, "language", "English")

        answer = generate_document_answer(
            request.question,
            matches,
            language
        )

        # Only allow filenames actually present in retrieved matches.
        allowed_sources = {
            match["filename"].strip().casefold(): match["filename"]
            for match in matches
            if match.get("filename")
        }

        # Extract explicit AI citations.
        cited_filenames = re.findall(
            r"\[Source:\s*(.*?)\]",
            answer,
            flags=re.IGNORECASE
        )

        verified_sources = []

        for filename in cited_filenames:
            filename = filename.strip()

            actual_filename = allowed_sources.get(
                filename.casefold()
            )

            if actual_filename and actual_filename not in verified_sources:
                verified_sources.append(actual_filename)

        return {
            "question": request.question,
            "answer": answer,
            "sources": verified_sources
        }

    except Exception as e:
        import logging
        import traceback

        logging.exception(
            "Error inside /ask-document endpoint: %s", str(e)
        )

        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"Document assistant error: {str(e)}"
        )

# --------------------------------------------------
# SCHEME DOCUMENT KNOWLEDGE BASE
# --------------------------------------------------

@app.post("/haqpath/upload-scheme")
async def upload_scheme(
    file: UploadFile = File(...),
    scheme_name: str = "Unknown Scheme",
    source_url: str = ""
):

    try:
        filename = validate_pdf_filename(file.filename)

        contents = await read_upload_safely(file)

        text, total_pages = extract_pdf_text(contents)

        chunks = split_text(text)

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No readable text found in this PDF."
            )

        stored_count = store_haqpath_chunks(
            chunks,
            filename,
            scheme_name,
            source_url
        )

        return {
            "scheme_name": scheme_name,
            "filename": filename,
            "total_pages": total_pages,
            "stored_chunks": stored_count,
            "message": "Scheme successfully added to Suvidha."
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to upload this scheme document."
        )

    finally:
        await file.close()


@app.post("/haqpath/search")
def search_haqpath(request: HaqPathSearchRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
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

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Scheme document search failed."
        )


@app.post("/haqpath/ask")
def ask_haqpath(request: HaqPathSearchRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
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
                "answer": (
                    "I couldn't find relevant information "
                    "in the available scheme documents."
                ),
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

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to answer your scheme question."
        )


# --------------------------------------------------
# BULK SCHEME PDF UPLOAD
# --------------------------------------------------

@app.post("/haqpath/upload-schemes-bulk")
async def upload_schemes_bulk(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a ZIP file containing PDFs."
        )

    try:
        contents = await file.read()

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="The ZIP file is empty."
            )

        if len(contents) > 100 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="ZIP file is too large. Maximum allowed size is 100 MB."
            )

        uploaded = []
        failed = []

        with zipfile.ZipFile(io.BytesIO(contents)) as archive:

            pdf_entries = [
                item for item in archive.infolist()
                if not item.is_dir()
                and item.filename.lower().endswith(".pdf")
            ]

            if len(pdf_entries) > 100:
                raise HTTPException(
                    status_code=413,
                    detail="A maximum of 100 PDFs can be uploaded at once."
                )

            for entry in pdf_entries:

                filename = Path(entry.filename).name

                try:
                    if entry.file_size > MAX_PDF_SIZE:
                        failed.append({
                            "filename": filename,
                            "error": "PDF exceeds the 15 MB size limit."
                        })
                        continue

                    pdf_data = archive.read(entry)

                    text, total_pages = extract_pdf_text(pdf_data)

                    chunks = split_text(text)

                    if not chunks:
                        failed.append({
                            "filename": filename,
                            "error": "No readable text found."
                        })
                        continue

                    scheme_name = (
                        filename.rsplit(".", 1)[0]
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
                        "pages": total_pages,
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

    except HTTPException:
        raise

    except zipfile.BadZipFile:
        raise HTTPException(
            status_code=400,
            detail="Invalid ZIP file."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Bulk scheme upload failed."
        )

    finally:
        await file.close()
@app.get("/debug-session/{session_id}")
def debug_session(session_id: str):
    return {"session_id": session_id}
@app.delete("/clear-session/{session_id}")
def delete_session(session_id: str):
    try:
        result = clear_session(session_id)
        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Unable to clear session documents."
        )

