# Gemini Context Caching PDF Q&A

An interactive Streamlit app to perform chapter-aware question answering over PDFs using Google Gemini's explicit context caching feature and semantic vector search for fallback.

---

## Features

- Secure user login and signup with password hashing.
- Dynamic selection of grade and subject PDF textbooks.
- PDF chunking by paragraphs enriched with metadata (unit/chapter, page).
- Local vector storage using FAISS with sentence transformer embeddings.
- Upload complete PDF text as cached content to Google Gemini for fast interactive Q&A.
- Runtime querying from cached context, minimizing costs and latency.
- Display answer with token usage metrics and optional highlighted source chunks.
- Easy extensibility and modular codebase.

---

## Requirements

- Python 3.8+
- [Streamlit](https://streamlit.io/)
- [PyMuPDF (fitz)](https://pymupdf.readthedocs.io/en/latest/)
- [LangChain Community](https://github.com/langchain-ai/langchain-community-experiments)
- [Sentence Transformers](https://www.sbert.net/)
- [Google GenAI Python SDK](https://github.com/googleapis/python-genai)
- bcrypt
- dotenv

Install all dependencies with:

pip install -r requirements.txt

text

---

## Folder Structure

project_root/
│
├── app.py # Streamlit app entry point
├── core.py # Core PDF processing, caching & querying logic
├── users.json # JSON file storing user credentials (auto-created)
├── requirements.txt # Python dependencies
├── .env # Environment variables (e.g. GOOGLE_API_KEY)
│
├── data/
│ └── grades/ # PDF textbooks organized by grade and subject
│ ├── Grade1/
│ │ ├── Maths.pdf
│ │ └── Science.pdf
│ ├── Grade2/
│ │ ├── Maths.pdf
│ │ └── Science.pdf
│ └── ... # more grades and subjects
│
├── vectordb/ # Local FAISS vector stores saved here after vectorization
│ └── Grade1_Maths/ # Example folder for a specific grade/subject
│
└── README.md # This documentation

text

---

## Setup Instructions

1. Clone or download this repo.

2. Create and activate a Python virtual environment:

python -m venv .venv
source .venv/bin/activate # Linux / macOS
.venv\Scripts\activate # Windows

text

3. Install dependencies:

pip install -r requirements.txt

text

4. Create a `.env` file with your Google Gemini API key:

GOOGLE_API_KEY=your_gemini_api_key_here

text

5. Place PDF textbooks in the `data/grades/<Grade>/<Subject>.pdf` folders.

6. Run the app:

streamlit run app.py

text

7. Sign up or log in, select a grade and subject, then convert and query PDFs.

---

## Notes

- Google Gemini explicit caching is a **paid feature**; ensure your API key has access and quota.
- Local vectorization is optional but can improve retrieval performance.
- Secure user data management with hashed passwords; do not share `users.json`.
- Customize chunking granularity and embedding model in `core.py` as needed.
- For larger deployments, consider server-side caching and database integration.

---

## License

MIT License — feel free to use and modify!