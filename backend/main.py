import io
import re
import zipfile
import logging
from pathlib import Path
import json

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException
)
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pypdf import PdfReader
from starlette.concurrency import run_in_threadpool


# --------------------------------------------------
# BACKEND IMPORTS
# Supports both local package execution and Render.
# --------------------------------------------------

try:
    from .schemes_data import SCHEMES, SCHEME_CATEGORIES
    from .ai_engine import (
        generate_haqpath_answer,
        generate_document_answer
    )
    from .vector_store import (
        store_chunks,
        search_chunks,
        clear_session,
        get_session_files,
        store_haqpath_chunks,
        search_haqpath_chunks
    )

except ImportError:
    from schemes_data import SCHEMES, SCHEME_CATEGORIES
    from ai_engine import (
        generate_haqpath_answer,
        generate_document_answer
    )
    from vector_store import (
        store_chunks,
        search_chunks,
        clear_session,
        get_session_files,
        store_haqpath_chunks,
        search_haqpath_chunks
    )


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MAX_PDF_SIZE = 15 * 1024 * 1024
MAX_PDF_PAGES = 300
MAX_TOP_K = 20
MAX_ZIP_SIZE = 100 * 1024 * 1024
MAX_BULK_PDFS = 100

app = FastAPI(
    title="Suvidha AI",
    description=(
        "Government scheme discovery and "
        "private-session PDF document assistant."
    ),
    version="2.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://haqpath-epxfdi6vn-rj-team6.vercel.app",
        "https://haqpath-mauve.vercel.app",
        "https://haqpath-ai.vercel.app",
        "https://suvidha-india.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

class EligibilityProfile(BaseModel):
    age: int = Field(ge=1, le=120)
    state: str = Field(min_length=2, max_length=100)
    area: str = ""
    occupation: str = ""
    income: int = Field(ge=0)

    gender: str = ""
    category: str = ""
    education_level: str = ""
    course: str = ""
    institution_type: str = ""
    academic_status: str = ""
    above_80th_percentile: str = "Not sure"
    regular_degree_course: str = "Not sure"
    receiving_other_scholarship: str = "Not sure"
    dropped_after_class12: str = "Not sure"

    # Scheme-specific fields. Unknown answers remain unknown, never a failure.
    pmjay_beneficiary_status: str = "Not sure"
    owns_pucca_house: str = "Not sure"
    previous_housing_benefit: str = "Not sure"
    has_cultivable_land: str = "Not sure"
    institutional_landholder: str = "Not sure"
    land_acquired_after_cutoff: str = "Not sure"
    family_has_exclusion_category: str = "Not sure"

    # CM KAMAL (Uttar Pradesh) fields
    voter_status: str = "Not sure"
    aadhaar_linked_dbt_account: str = "Not sure"
    applicant_or_spouse_income_tax_payer: str = "Not sure"
    family_has_government_employee: str = "Not sure"
    applicant_is_government_contract_worker: str = "Not sure"
    elected_public_representative: str = "Not sure"
    another_woman_applied_in_family: str = "Not sure"

    language: str = "English"


class SearchRequest(BaseModel):
    question: str = Field(min_length=1, max_length=5000)
    session_id: str = Field(min_length=16, max_length=128)
    top_k: int = Field(default=5, ge=1, le=MAX_TOP_K)
    language: str = "English"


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
    step = chunk_size - overlap

    for start in range(0, len(text), step):
        chunk = text[start:start + chunk_size].strip()

        if chunk:
            chunks.append(chunk)

    return chunks


def validate_pdf_filename(filename):
    """Return a safe filename without directory paths."""

    if not filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is missing."
        )

    filename = filename.replace("\\", "/").rsplit("/", 1)[-1]

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    return filename


async def read_upload_safely(file: UploadFile):
    """Read a PDF without exceeding the upload size limit."""

    contents = await file.read(MAX_PDF_SIZE + 1)

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    if len(contents) > MAX_PDF_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Maximum PDF upload size is 15 MB."
        )

    return contents


def extract_pdf_text(contents):
    """Extract text from a PDF and validate its page count."""

    try:
        pdf = PdfReader(io.BytesIO(contents), strict=False)

        if pdf.is_encrypted:
            try:
                if not pdf.decrypt(""):
                    raise HTTPException(
                        status_code=400,
                        detail=(
                            "Password-protected PDFs are "
                            "not supported."
                        )
                    )
            except HTTPException:
                raise
            except Exception:
                raise HTTPException(
                    status_code=400,
                    detail="Unable to open this protected PDF."
                )

        total_pages = len(pdf.pages)

        if total_pages > MAX_PDF_PAGES:
            raise HTTPException(
                status_code=413,
                detail="Maximum allowed PDF length is 300 pages."
            )

        extracted_pages = []

        for page in pdf.pages:
            extracted_pages.append(page.extract_text() or "")

        return "\n".join(extracted_pages), total_pages

    except HTTPException:
        raise

    except Exception:
        logger.exception("PDF text extraction failed.")

        raise HTTPException(
            status_code=400,
            detail=(
                "Unable to read this PDF. "
                "Please upload a valid PDF."
            )
        )


def unique_sources(matches):
    """Return unique filenames in their original order."""

    sources = []
    seen = set()

    for match in matches:
        filename = match.get("filename")

        if filename and filename not in seen:
            seen.add(filename)
            sources.append(filename)

    return sources


def get_search_results(results):
    """Safely extract the first result group from vector search."""

    documents = results.get("documents") or [[]]
    metadatas = results.get("metadatas") or [[]]

    return (
        documents[0] if documents else [],
        metadatas[0] if metadatas else []
    )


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


FIELD_QUESTIONS = {
    "has_cultivable_land": {
        "question": "Does your family own cultivable agricultural land?",
        "hindi": "Kya aapke parivaar ke paas kheti yogya zameen hai?",
        "options": ["Yes", "No", "Not sure"],
    },
    "institutional_landholder": {
        "question": "Is the land held by an institution rather than an individual farmer?",
        "hindi": "Kya zameen kisi sanstha ke naam par hai?",
        "options": ["Yes", "No", "Not sure"],
    },
    "family_has_exclusion_category": {
        "question": "Does any family member fall under a PM-KISAN exclusion category?",
        "hindi": "Kya parivaar ka koi sadasya PM-KISAN ki apvaad shreni mein aata hai?",
        "options": ["Yes", "No", "Not sure"],
    },
    "owns_pucca_house": {
        "question": "Does your family own a pucca house anywhere in India?",
        "hindi": "Kya aapke parivaar ke paas Bharat mein kahin pakka ghar hai?",
        "options": ["Yes", "No", "Not sure"],
    },
    "previous_housing_benefit": {
        "question": "Has your family received a government housing benefit in the last 20 years?",
        "hindi": "Kya pichhle 20 saalon mein parivaar ko sarkari awas yojana ka labh mila hai?",
        "options": ["Yes", "No", "Not sure"],
    },
    
    "above_80th_percentile": {
        "question": "Were you above the 80th percentile in your Class 12 board results?",
        "hindi": "Kya aap Class 12 board pariksha mein 80th percentile se upar the?",
        "options": ["Yes", "No", "Not sure"],
    },
    "regular_degree_course": {
        "question": "Are you pursuing a regular degree course?",
        "hindi": "Kya aap regular degree course kar rahe hain?",
        "options": ["Yes", "No", "Not sure"],
    },
    "receiving_other_scholarship": {
        "question": "Are you receiving another scholarship or fee reimbursement?",
        "hindi": "Kya aapko koi doosri scholarship ya fee reimbursement mil raha hai?",
        "options": ["Yes", "No", "Not sure"],
    },
    "dropped_after_class12": {
        "question": "Did you discontinue studies after Class 12?",
        "hindi": "Kya aapne Class 12 ke baad padhai chhod di thi?",
        "options": ["Yes", "No", "Not sure"],
    },
    "pmjay_beneficiary_status": {
        "question": "Are you listed as an eligible PM-JAY beneficiary?",
        "hindi": "Kya aap PM-JAY ki labharthi suchi mein hain?",
        "options": ["Yes", "No", "Not sure"],
    },
    "voter_status": {
        "question": "Is your name on the Uttar Pradesh voter list, or have you applied using Form-6?",
        "hindi": "Kya aapka naam UP voter list mein hai, ya aapne Form-6 se apply kiya hai?",
        "options": ["Registered", "Form-6 applied", "Neither", "Not sure"],
    },
    "aadhaar_linked_dbt_account": {
        "question": "Do you have an active bank account in your own name linked to Aadhaar and DBT?",
        "hindi": "Kya aapke apne naam ka active bank account Aadhaar aur DBT se linked hai?",
        "options": ["Yes", "No", "Not sure"],
    },
    "applicant_or_spouse_income_tax_payer": {
        "question": "Are you or your husband/wife an income-tax payer?",
        "hindi": "Kya aap ya aapke pati/patni income-tax bharte hain?",
        "options": ["Yes", "No", "Not sure"],
    },
        "family_has_government_employee": {
        "question": "Does anyone in your family work in Central/State Government, a PSU, or a local body?",
        "hindi": "Kya aapke parivaar mein koi Kendra/Rajya Sarkar, PSU ya local body mein kaam karta hai?",
        "options": ["Yes", "No", "Not sure"],
    },
    "applicant_is_government_contract_worker": {
        "question": "Do you work in a government department on a contract, outsourced, or honorarium basis?",
        "hindi": "Kya aap kisi sarkari vibhag mein contract, outsourced ya honorarium par kaam karti hain?",
        "options": ["Yes", "No", "Not sure"],
    },
    "elected_public_representative": {
        "question": "Are you or your husband/wife an elected public representative (other than a Gram Panchayat member)?",
        "hindi": "Kya aap ya aapke pati/patni chuney hue janpratinidhi hain (Gram Panchayat sadasya ko chhodkar)?",
        "options": ["No", "Yes - Gram Panchayat member", "Yes - other elected office", "Not sure"],
    },
    "another_woman_applied_in_family": {
        "question": "Has another woman in your family already applied for CM KAMAL?",
        "hindi": "Kya aapke parivaar ki kisi doosri mahila ne CM KAMAL ke liye apply kiya hai?",
        "options": ["Yes", "No", "Not sure"],
    },
}


def _normalise(value):
    return str(value).strip().casefold() if value is not None else ""


def _is_unknown(value, rule):
    unknowns = rule.get("missing_values", ["", "not sure", "unknown", "prefer not to say"])
    return value is None or _normalise(value) in {_normalise(x) for x in unknowns}


def _rule_matches(actual, rule):
    operator = rule.get("operator", "equals")
    expected = rule.get("value")
    if operator == "equals":
        return _normalise(actual) == _normalise(expected)
    if operator == "not_equals":
        return _normalise(actual) != _normalise(expected)
    if operator == "in":
        return _normalise(actual) in {_normalise(x) for x in rule.get("values", [])}
    if operator == "range":
        number = float(actual)
        return float(rule["min"]) <= number <= float(rule["max"])
    return True



def _evaluate_schemes(profile):
    results = []

    for scheme in SCHEMES:
        # PM-JAY appears only when the user confirms beneficiary status.
        if (
            scheme.get("id") == "PM-JAY"
            and _normalise(profile.pmjay_beneficiary_status) != "yes"
        ):
            continue

        # Filter schemes by known occupation.
        target_occupations = scheme.get("target_occupations", [])
        user_occupation = _normalise(profile.occupation)

        unknown_occupations = {
            "", "not sure", "unknown", "prefer not to say"
        }

        if (
            target_occupations
            and user_occupation not in unknown_occupations
            and user_occupation not in {
                _normalise(item) for item in target_occupations
            }
        ):
            continue

        eligibility = scheme.get("eligibility", {})
        rules = eligibility.get("rules", [])

        reasons = []
        missing_fields = []
        passed_weight = 0.0
        total_weight = sum(
            float(rule.get("weight", 1)) for rule in rules
        ) or 1.0

        failed = False

        for rule in rules:
            field = rule.get("field")
            actual = getattr(profile, field, None)
            weight = float(rule.get("weight", 1))

            if _is_unknown(actual, rule):
                missing_fields.append(field)
                reasons.append(f"Please confirm: {field}")
                continue

            try:
                matched = _rule_matches(actual, rule)
            except (TypeError, ValueError, KeyError):
                matched = False

            if matched:
                passed_weight += weight
            else:
                reasons.append(
                    rule.get(
                        "failure_reason",
                        f"Your answer for {field} does not meet this scheme's condition."
                    )
                )
                failed = True

        # A known failed eligibility condition excludes the scheme.
        if failed:
            continue

        status = (
            "Needs more information"
            if missing_fields
            else "Potentially relevant"
        )

        if not missing_fields:
            reasons.insert(0, "All configured eligibility checks passed.")

        score = (passed_weight / total_weight) * 70

        if (
            target_occupations
            and user_occupation in {
                _normalise(x) for x in target_occupations
            }
        ):
            score += 20

        target_areas = scheme.get("target_areas", [])
        if (
            target_areas
            and _normalise(profile.area) in {
                _normalise(x) for x in target_areas
            }
        ):
            score += 5

        score += float(scheme.get("priority", 0)) / 10

        income_category = None
        for band in eligibility.get("income_bands", []):
            if (
                band.get("min", 0)
                <= profile.income
                <= band.get("max", float("inf"))
            ):
                income_category = band.get("name")
                break

        results.append({
            "scheme_id": scheme["id"],
            "scheme_name": scheme["name"],
            "category": scheme.get("category", "Other"),
            "status": status,
            "reasons": reasons,
            "relevance_score": round(score, 2),
            "income_category": income_category,
            "benefits": scheme.get(
                "benefits", "See official scheme guidelines."
            ),
            "documents": scheme.get("documents", []),
            "official_url": scheme.get("official_url", ""),
            "application_url": scheme.get(
                "application_url", scheme.get("official_url", "")
            ),
            "verification_note": scheme.get(
                "verification_note",
                "Check the official portal for current conditions."
            ),
            "disclaimer": (
                "This is a preliminary guidance result, not an approval "
                "or guarantee of benefits. The department verifies final eligibility."
            )
        })

    results.sort(
        key=lambda item: item["relevance_score"],
        reverse=True
    )

    return results

def _build_followups(results, language):
    questions, seen = [], set()
    for result in results:
        for reason in result.get("reasons", []):
            if not reason.startswith("Please confirm: "):
                continue
            field = reason.split(": ", 1)[1]
            item = FIELD_QUESTIONS.get(field)
            if not item or field in seen:
                continue
            seen.add(field)
            questions.append({
                "id": field,
                "question": item["hindi"] if language.lower() == "hindi" else item["question"],
                "options": item["options"],
                "scheme_name": result["scheme_name"],
            })
            if len(questions) >= 8:
                return questions
    return questions


@app.post("/haqpath/check-eligibility")
def check_eligibility(profile: EligibilityProfile):
    results = _evaluate_schemes(profile)
    return {"results": results, "total": len(results)}


@app.post("/haqpath/find-schemes")
def find_schemes(profile: EligibilityProfile):
    language = "Hindi" if profile.language.lower() == "hindi" else "English"
    all_results = _evaluate_schemes(profile)
    follow_up_questions = _build_followups(all_results, language)

    query = f"""Find official government scheme information relevant to this citizen.
Age: {profile.age}
State: {profile.state}
Area: {profile.area}
Gender: {profile.gender}
Occupation: {profile.occupation}
Annual family income: INR {profile.income}
Social category: {profile.category}
Education level: {profile.education_level}
Course: {profile.course}
Institution type: {profile.institution_type}
Academic status: {profile.academic_status}
PM-JAY beneficiary status: {profile.pmjay_beneficiary_status}
Owns pucca house: {profile.owns_pucca_house}
Previous housing benefit: {profile.previous_housing_benefit}
Has cultivable land: {profile.has_cultivable_land}
Institutional landholder: {profile.institutional_landholder}
Family has exclusion category: {profile.family_has_exclusion_category}
Voter status: {profile.voter_status}
Aadhaar-linked DBT account: {profile.aadhaar_linked_dbt_account}
Applicant or spouse income tax payer: {profile.applicant_or_spouse_income_tax_payer}
Family has government employee: {profile.family_has_government_employee}
Applicant is government contract worker: {profile.applicant_is_government_contract_worker}
Elected public representative: {profile.elected_public_representative}
Another woman applied in family: {profile.another_woman_applied_in_family}
Scheme assessments: {', '.join(item['scheme_name'] + ' (' + item['status'] + ')' for item in all_results[:8])}
Use only retrieved official scheme documents. Explain the most relevant schemes first, benefits, what remains unconfirmed, next steps and official application sources. Never claim approval or invent a benefit, amount, deadline or condition. Respond in {language}."""

    try:
        retrieved = search_haqpath_chunks(query, top_k=12)
        documents, metadatas = get_search_results(retrieved)
        matches = []
        for document, metadata in zip(documents, metadatas):
            matches.append({
                "content": document,
                "scheme_name": metadata.get("scheme_name"),
                "filename": metadata.get("filename"),
                "source_url": metadata.get("source_url"),
            })

        # Only retrieve documents belonging to schemes that passed
        # the rule-based eligibility screening.
        allowed_scheme_names = {
            _normalise(item["scheme_name"])
            for item in all_results
        }

        matches = [
            match for match in matches
            if _normalise(match.get("scheme_name", ""))
            in allowed_scheme_names
        ]


            # Build trusted scheme catalogue context from rule-based results.
        scheme_context = []

        for item in all_results[:8]:
            scheme_context.append({
                "scheme_name": item["scheme_name"],
                "category": item.get("category"),
                "status": item.get("status"),
                "reasons": item.get("reasons", []),
                "benefits": item.get("benefits"),
                "documents": item.get("documents", []),
                "official_url": item.get("official_url"),
                "application_url": item.get("application_url"),
                "verification_note": item.get("verification_note"),
                "disclaimer": item.get("disclaimer"),
            })

        if scheme_context:
            try:
                combined_matches = [{
                    "scheme_name": "Configured scheme assessments",
                    "filename": "Suvidha verified scheme catalogue",
                    "source_url": "",
                    "content": (
                        "RULE-BASED SCHEME ASSESSMENTS:\n"
                        + json.dumps(
                            scheme_context,
                            ensure_ascii=False,
                            indent=2
                        )
                    )
                }]

                combined_matches.extend(matches)

                answer = generate_haqpath_answer(
                    query,
                    combined_matches,
                    language
                )

            except Exception:
                logger.exception(
                    "Scheme explanation generation failed."
                )
                answer = (
                    "Yeh prarambhik scheme assessment hai. "
                    "Diye gaye follow-up questions ka jawab dein."
                    if language == "Hindi"
                    else
                    "This is a preliminary scheme assessment. "
                    "Please answer the follow-up questions provided."
                )
        else:
            answer = (
                "Yeh prarambhik scheme assessment hai. "
                "Diye gaye follow-up questions ka jawab dein."
                if language == "Hindi"
                else
                "This is a preliminary scheme assessment. "
                "Please answer the follow-up questions provided."
            )
       
        # Include sources only for schemes in the rule-based results.
        sources = []
        seen = set()

        for match in matches:
            url = match.get("source_url")
            if url and url not in seen:
                seen.add(url)
                sources.append({
                    "scheme_name": match.get("scheme_name"),
                    "filename": match.get("filename"),
                    "source_url": url
                })

        for item in all_results:
            url = item.get("official_url")
            if url and url not in seen:
                seen.add(url)
                sources.append({
                    "scheme_name": item["scheme_name"],
                    "filename": "Official scheme portal",
                    "source_url": url
                })

        return {
            "answer": answer,
            "sources": sources,
            "follow_up_questions": follow_up_questions,
            "results": all_results,
            "total_results": len(all_results),
            "excluded_count": max(0, len(SCHEMES) - len(all_results))
        }


    except Exception:
        logger.exception("Scheme discovery failed.")
        raise HTTPException(status_code=500, detail="Unable to find schemes. Please try again.")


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
            extract_pdf_text,
            contents
        )

        chunks = split_text(text)

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail=(
                    "No readable text was found in this PDF. "
                    "Scanned PDFs may require OCR."
                )
            )

        stored_count = await run_in_threadpool(
            store_chunks,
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

    except Exception:
        logger.exception("PDF upload failed.")

        raise HTTPException(
            status_code=500,
            detail="PDF upload failed. Please try again."
        )

    finally:
        await file.close()


@app.post("/search")
def search_documents(request: SearchRequest):

    try:
        results = search_chunks(
            request.question,
            session_id=request.session_id,
            top_k=request.top_k
        )

        documents, metadatas = get_search_results(results)
        distances = (results.get("distances") or [[]])[0]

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
        logger.exception("Document search failed.")

        raise HTTPException(
            status_code=500,
            detail="Document search failed. Please try again."
        )


@app.post("/ask-document")
def ask_document(request: SearchRequest):

    try:
        results = search_chunks(
            request.question,
            session_id=request.session_id,
            top_k=request.top_k
        )

        documents, metadatas = get_search_results(results)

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

        answer = generate_document_answer(
            request.question,
            matches,
            request.language
        )

        # Only accept citations matching retrieved filenames.
        allowed_sources = {
            match["filename"].strip().casefold(): match["filename"]
            for match in matches
            if match.get("filename")
        }

        cited_filenames = re.findall(
            r"\[Source:\s*(.*?)\]",
            answer,
            flags=re.IGNORECASE
        )

        verified_sources = []

        for filename in cited_filenames:

            actual_filename = allowed_sources.get(
                filename.strip().casefold()
            )

            if (
                actual_filename
                and actual_filename not in verified_sources
            ):
                verified_sources.append(actual_filename)

        return {
            "question": request.question,
            "answer": answer,
            "sources": verified_sources
        }

    except Exception:
        logger.exception("Document assistant failed.")

        raise HTTPException(
            status_code=500,
            detail="Document assistant error. Please try again."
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
        logger.exception("Scheme PDF upload failed.")

        raise HTTPException(
            status_code=500,
            detail="Unable to upload this scheme document."
        )

    finally:
        await file.close()


@app.post("/haqpath/search")
def search_haqpath(request: HaqPathSearchRequest):

    try:
        results = search_haqpath_chunks(
            request.question,
            top_k=request.top_k
        )

        documents, metadatas = get_search_results(results)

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
        logger.exception("Scheme document search failed.")

        raise HTTPException(
            status_code=500,
            detail="Scheme document search failed."
        )


@app.post("/haqpath/ask")
def ask_haqpath(request: HaqPathSearchRequest):

    try:
        results = search_haqpath_chunks(
            request.question,
            top_k=request.top_k
        )

        documents, metadatas = get_search_results(results)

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
        logger.exception("Scheme question answering failed.")

        raise HTTPException(
            status_code=500,
            detail="Unable to answer your scheme question."
        )


# --------------------------------------------------
# BULK SCHEME PDF UPLOAD
# --------------------------------------------------

@app.post("/haqpath/upload-schemes-bulk")
async def upload_schemes_bulk(file: UploadFile = File(...)):

    try:
        if (
            not file.filename
            or not file.filename.lower().endswith(".zip")
        ):
            raise HTTPException(
                status_code=400,
                detail="Please upload a ZIP file containing PDFs."
            )

        contents = await file.read(MAX_ZIP_SIZE + 1)

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="The ZIP file is empty."
            )

        if len(contents) > MAX_ZIP_SIZE:
            raise HTTPException(
                status_code=413,
                detail="ZIP file exceeds the 100 MB size limit."
            )

        uploaded = []
        failed = []

        with zipfile.ZipFile(io.BytesIO(contents)) as archive:

            pdf_entries = [
                item for item in archive.infolist()
                if (
                    not item.is_dir()
                    and item.filename.lower().endswith(".pdf")
                )
            ]

            if len(pdf_entries) > MAX_BULK_PDFS:
                raise HTTPException(
                    status_code=413,
                    detail="A maximum of 100 PDFs can be uploaded at once."
                )

            for entry in pdf_entries:

                filename = Path(
                    entry.filename.replace("\\", "/")
                ).name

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
                    logger.exception(
                        "Bulk upload failed for %s",
                        filename
                    )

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
        logger.exception("Bulk scheme upload failed.")

        raise HTTPException(
            status_code=500,
            detail="Bulk scheme upload failed."
        )

    finally:
        await file.close()


# --------------------------------------------------
# SESSION MANAGEMENT
# --------------------------------------------------

@app.get("/session-files/{session_id}")
def session_files(session_id: str):
    """List only the filenames stored under the supplied browser session ID."""
    if not session_id or len(session_id) < 16 or len(session_id) > 128:
        raise HTTPException(status_code=400, detail="Invalid session ID.")
    files = get_session_files(session_id)
    return {
        "files": [
            {"name": filename, "chunks": chunk_count}
            for filename, chunk_count in files.items()
        ]
    }


@app.get("/debug-session/{session_id}")
def debug_session(session_id: str):
    return {"session_id": session_id}


@app.delete("/clear-session/{session_id}")
def delete_session(session_id: str):

    try:
        result = clear_session(session_id)
        return result

    except Exception:
        logger.exception("Session cleanup failed.")

        raise HTTPException(
            status_code=500,
            detail="Unable to clear session documents."
        )