#core.py
import os
import fitz
import io
import re
from dotenv import load_dotenv
from google import genai
from google.genai import types
from langchain_community.vectorstores import FAISS
from langchain.embeddings.sentence_transformer import SentenceTransformerEmbeddings
from langchain.docstore.document import Document

# --- Setup ---
load_dotenv()
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
embedding = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

def get_available_grades_and_subjects(base_dir):
    grade_subject_map = {}
    if not os.path.exists(base_dir):
        return grade_subject_map
    for grade_folder in os.listdir(base_dir):
        grade_path = os.path.join(base_dir, grade_folder)
        if os.path.isdir(grade_path):
            pdfs = [f for f in os.listdir(grade_path) if f.endswith(".pdf")]
            grade_subject_map[grade_folder] = [os.path.splitext(pdf)[0] for pdf in pdfs]
    return grade_subject_map

def detect_unit(text_line):
    match = re.match(r"^(UNIT\s+\d+[:\-\s].*)$", text_line.strip(), re.IGNORECASE)
    if match:
        return match.group(1).strip().upper()
    return None

def vectorize_pdf(grade, subject, pdf_path):
    doc = fitz.open(pdf_path)
    documents = []
    current_unit = "Unknown Unit"
    for page_num, page in enumerate(doc, start=1):
        text = page.get_text().strip()
        if not text:
            continue
        lines = text.split('\n')
        for line in lines[:5]:
            unit_candidate = detect_unit(line)
            if unit_candidate:
                current_unit = unit_candidate
                break
        paragraphs = []
        para_buffer = []
        for line in lines:
            if line.strip() == "":
                if para_buffer:
                    paragraph_text = "\n".join(para_buffer).strip()
                    if paragraph_text:
                        paragraphs.append(paragraph_text)
                    para_buffer = []
            else:
                para_buffer.append(line)
        if para_buffer:
            paragraph_text = "\n".join(para_buffer).strip()
            if paragraph_text:
                paragraphs.append(paragraph_text)
        for para_text in paragraphs:
            documents.append(Document(
                page_content=para_text,
                metadata={
                    "grade": grade,
                    "subject": subject,
                    "page": page_num,
                    "unit": current_unit
                }
            ))
    vectordb = FAISS.from_documents(documents, embedding)
    os.makedirs("vectordb", exist_ok=True)
    vectordb.save_local(f"vectordb/{grade}_{subject}")

def extract_full_text_with_pages(pdf_path):
    doc = fitz.open(pdf_path)
    full_text = []
    for page_num, page in enumerate(doc, start=1):
        text = page.get_text()
        full_text.append(f"[Page {page_num}]\n{text.strip()}\n")
    return "\n".join(full_text)

def cache_pdf_context_to_gemini(pdf_path):
    full_text = extract_full_text_with_pages(pdf_path)
    full_text_bytes = io.BytesIO(full_text.encode("utf-8"))
    uploaded_file = client.files.upload(
        file=full_text_bytes,
        config={"mime_type": "text/plain"}
    )
    cached_content = client.caches.create(
        model="gemini-2.0-flash-001",
        config=types.CreateCachedContentConfig(
            system_instruction="You are an AI assistant that answers questions using only the following document context.",
            contents=[uploaded_file]
        )
    )
    return cached_content.name

def load_vectors_and_query_with_cache(cache_name, query):
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=[query],
        config=types.GenerateContentConfig(
            cached_content=cache_name
        )
    )
    usage = response.usage_metadata
    return response.text.strip(), usage.prompt_token_count, usage.candidates_token_count, [], []
