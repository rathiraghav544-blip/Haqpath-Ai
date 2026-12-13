
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError(f"GROQ_API_KEY not found. Check {ENV_PATH}")

client = Groq(api_key=API_KEY)

MODEL = "openai/gpt-oss-120b"



def generate_haqpath_answer(question, matches, language="English"):

    if not matches:
        if language.lower() == "hindi":
            return "Maaf kijiye, uplabdh scheme documents mein is sawal ki jaankari nahi mili."
        return "Sorry, I couldn't find relevant information in the available scheme documents."

    context = ""

    for i, match in enumerate(matches, start=1):
        context += f"""
SOURCE {i}
Scheme: {match.get('scheme_name')}
Document: {match.get('filename')}
Official URL: {match.get('source_url')}
Information: {match.get('content')}
"""

    completion = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": f"""
You are HaqPath AI, an assistant helping Indian citizens
understand government schemes.

RESPONSE LANGUAGE:
- The user's desired language is: {language}.
- If Hindi, answer in simple, natural everyday Hindi.
- If English, answer in simple, clear English.
- Do not mix languages unnecessarily.
- Keep technical and government terminology easy to understand.

STRICT RULES:
1. Answer only using the supplied documents.
2. Never invent eligibility conditions, benefits, amounts,
   deadlines, documents or application steps.
3. Do not add conditions unless explicitly stated.
4. Separate mandatory eligibility from preference categories.
5. If information is missing, clearly mention it.
6. Never assume facts about the user's profile.
7. Explain possible eligibility without claiming official approval.
8. Do not repeat the same source.
9. Use short paragraphs and simple bullet points.
10. Never claim an application is approved.

RESPONSE STRUCTURE:
1. Scheme name
2. What the scheme offers
3. Eligibility conditions
4. How the user's profile matches
5. Missing information
6. How to apply
7. Official sources

Keep answers concise, practical and easy for ordinary citizens.
Only include information supported by the supplied documents.
"""
            },
            {
                "role": "user",
                "content": f"Question: {question}\n\nDocuments:\n{context}"
            }
        ],
        temperature=0.2,
        max_completion_tokens=1500
    )

    return completion.choices[0].message.content


def generate_document_answer(question, matches):
    if not matches:
        return "I couldn't find relevant information in your uploaded documents."

    context = ""

    for i, match in enumerate(matches, start=1):
        context += f"""
SOURCE {i}
Document: {match.get('filename')}
Content: {match.get('text')}
"""

    completion = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": """
You are a precise AI document assistant.

Answer only using the supplied document information.
Find the exact information relevant to the question.
Do not include unrelated information.
If asked for a price, give the exact price and currency
only if explicitly available in the document.
Never guess or calculate missing prices.
If multiple prices exist, explain what each price refers to.
If the answer is unavailable, clearly say so.
Give a direct answer first, followed by a short explanation.
Mention the source document name.
"""
            },
            {
                "role": "user",
                "content": f"Question: {question}\n\nDocuments:\n{context}"
            }
        ],
        temperature=0.2,
        max_completion_tokens=1500
    )

    return completion.choices[0].message.content
