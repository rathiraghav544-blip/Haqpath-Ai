# 🇮🇳 Suvidha — Your Rights. Your Opportunities.

<p align="center">
  An AI-powered platform that helps people discover relevant government schemes and understand their documents through simple, accessible interactions.
</p>

<p align="center">
  <a href="https://suvidha-india.vercel.app/"><strong>Live Demo</strong></a> ·
  <a href="https://github.com/rathiraghav544-blip/Suvidha-Ai"><strong>Source Code</strong></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=white" />
  <img src="https://img.shields.io/badge/Python-FastAPI-009688?logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/AI-Groq-orange" />
  <img src="https://img.shields.io/badge/Deployment-Vercel%20%7C%20Render-black" />
</p>

---

## Overview

Finding the right government scheme or understanding official documents can be difficult because information is often scattered across multiple sources and written in complex language.

**Suvidha** aims to make this process simpler.

It brings together two AI-powered experiences:

- **Government Scheme Explorer:** Helps users discover potentially relevant government schemes based on their profile.
- **My Documents:** Allows users to upload PDF documents and ask questions about their contents in natural language.

The goal is simple: make useful information easier to discover, understand, and act upon.

## Product Preview

### 1. Home — A simple starting point

![Suvidha Homepage](screenshots/homepage.png)

### 2. Government Scheme Explorer

![Scheme Explorer](screenshots/scheme-explorer.png)

### 3. Relevant Scheme Results

![Relevant Scheme](screenshots/relevant-scheme.png)

### 4. My Documents — Ask questions about PDFs

![My Documents](screenshots/my-documents.png)

---

## Core Features

### Government Scheme Explorer

- Collects relevant user information through a guided profile.
- Identifies potentially relevant government schemes.
- Provides understandable explanations of scheme benefits and eligibility requirements.
- Highlights missing information where additional confirmation is needed.
- Supports a simpler way to explore opportunities across different categories.

### My Documents

- Upload PDF documents and ask questions in natural language.
- Retrieves relevant document content to support AI-generated answers.
- Uses session-based document separation to prevent one session's uploaded documents from appearing in another session's retrieval results.
- Provides document-grounded responses rather than relying only on general AI knowledge.

### Designed for Accessibility

- Simple, approachable interface.
- English and Hindi language support in the Scheme Explorer.
- Clear explanations designed for everyday users.

---

## How It Works

Suvidha combines a React frontend, a FastAPI backend, retrieval-based information processing, and an AI language model.

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]

    C --> D[Scheme Explorer]
    C --> E[My Documents]

    D --> F[Scheme Knowledge Base]
    E --> G[PDF Processing]
    G --> H[BM25-Based Retrieval]

    F --> I[AI Response Generation]
    H --> I

    I --> J[Groq API]
    J --> K[Response to User]
```

### Scheme Explorer Workflow

1. User provides relevant profile details.
2. The backend evaluates available scheme information.
3. Relevant information is selected and passed for AI-assisted explanation.
4. The response presents potential relevance, benefits, and missing eligibility details.

### Document Assistant Workflow

1. User uploads a PDF.
2. The backend extracts and processes document text.
3. Text is divided into searchable chunks.
4. BM25-based retrieval identifies relevant content for a question.
5. The retrieved context is used to generate an answer through the AI model.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 19, Vite, JavaScript |
| Backend | Python, FastAPI |
| AI | Groq API, GPT-OSS-120B |
| Retrieval | BM25-based lexical retrieval |
| Document Processing | PDF text extraction and chunking |
| Deployment | Vercel, Render |
| Version Control | Git, GitHub |

---

## Engineering Highlights

This project involved more than connecting an AI API to a user interface.

Some of the engineering decisions and challenges included:

- **Retrieval-based responses:** Implemented BM25-style lexical retrieval to identify relevant document content without depending on a heavyweight vector database.
- **Session isolation:** Added session-based filtering for uploaded documents to keep retrieval scoped to the relevant session.
- **Modular backend:** Separated API handling, AI response generation, scheme information, and retrieval logic.
- **Eligibility-aware responses:** Designed scheme recommendations to avoid treating missing information as confirmed eligibility.
- **Deployment:** Connected a React frontend hosted on Vercel with a FastAPI backend deployed on Render.

---

## Run Locally

### Prerequisites

- Node.js and npm
- Python 3.10+
- A Groq API key

### 1. Clone the repository

```bash
git clone https://github.com/rathiraghav544-blip/Suvidha-Ai.git
cd Suvidha-AI
```

### 2. Set up the backend

```bash
pip install -r backend/requirements.txt
```

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Start the backend from the project root:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

### 3. Set up the frontend

Open another terminal:

```bash
npm install
```

Create a frontend `.env` file in the project root:

```env
VITE_API_URL=http://localhost:8000
```

Start the development server:

```bash
npm run dev
```

Open the local URL displayed by Vite in your browser.

---

## Project Structure

```text
Suvidha/
│
├── api/
│   └── index.py
│
├── backend/
│   ├── main.py
│   ├── ai_engine.py
│   ├── schemes_data.py
│   ├── vector_store.py
│   ├── haqpath_knowledge.json
│