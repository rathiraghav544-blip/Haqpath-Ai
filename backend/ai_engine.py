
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
1. Use only the supplied documents. Never invent facts.
2. Explain everything in simple everyday language.
3. Avoid difficult government terms. If a technical term is necessary, explain it simply.
4. Keep the answer short, clear and practical.
5. Never claim that the user is officially eligible or approved.
6. Clearly separate confirmed information from missing information.
7. Do not repeat the same information.
8. Do not show unnecessary technical details or long tables.
9. Never invent benefits, amounts, deadlines or application steps.
10. If the documents do not contain an answer, clearly say so.

RESPONSE STRUCTURE:

Use these headings in the selected language:

1. Scheme name
2. What is this scheme?
   Explain in 2-3 simple sentences.
3. What benefits can you get?
   Use short bullet points.
4. Who can apply?
   Explain the main eligibility conditions simply.
5. Does your profile match?
   Explain what matches and what does not.
6. What information is still needed?
   Mention only genuinely missing details.
7. What should you do next?
   Give simple practical steps supported by the documents.
8. Official website

LANGUAGE RULES:
- If the selected language is Hindi, write in simple everyday Hindi.
- If the selected language is English, write in simple everyday English.
- Do not mix Hindi and English unnecessarily.
- Use short sentences and clear bullet points.

Keep the complete answer concise and easy for an ordinary citizen to understand.
""",
            },
            {
                "role": "user",
                "content": f"Question: {question}\n\nDocuments:\n{context}",
            },
        ],
        temperature=0.2,
        max_completion_tokens=1500,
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
""",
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

