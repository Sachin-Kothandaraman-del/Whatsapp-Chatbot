from config import *;
# import pdfplumber
import json
from sentence_transformers import SentenceTransformer, util
import sqlite3
import pickle
import numpy as np
from groq import AsyncGroq
import logging
import fitz
import faiss
import os
import time
# === Configurations for PDF-based Issue Query ===
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
# === Configurations for PDF-based Issue Query ===

# Initialize Async Groq Client
async_client = AsyncGroq(api_key=GROQ_API_KEY)

import spacy
nlp = spacy.load("en_core_web_sm")

# === File Management ===
def get_file_modification_time(file_path):
    try:
        return os.path.getmtime(file_path)
    except Exception as e:
        logger.error(f"Error getting modification time for {file_path}: {e}")
        return 0

def check_files_status():
    """Check the status of required files and return what needs to be refreshed"""
    try:
        pdf_mod_time = get_file_modification_time(PDF_PATH)
        logger.info(f"Checking {PDF_PATH} for modifications at startup")
        logger.info(f"Current {PDF_PATH} modded time: {pdf_mod_time}")

        refresh_needed = {
            "knowledge_base": False,
            "faiss_index": False
        }

        # Check knowledge base
        if not os.path.exists(KNOWLEDGE_BASE_FILE):
            logger.info(f"Missing file: {KNOWLEDGE_BASE_FILE}")
            refresh_needed["knowledge_base"] = True
        else:
            kb_mod_time = get_file_modification_time(KNOWLEDGE_BASE_FILE)
            if pdf_mod_time > kb_mod_time:
                logger.info(f"PDF is newer than {KNOWLEDGE_BASE_FILE}")
                refresh_needed["knowledge_base"] = True

        # Check FAISS index
        if not os.path.exists(FAISS_INDEX_FILE):
            logger.info("Missing file: faiss_index.bin")
            refresh_needed["faiss_index"] = True
        else:
            faiss_mod_time = get_file_modification_time(FAISS_INDEX_FILE)
            if pdf_mod_time > faiss_mod_time:
                logger.info("PDF is newer than faiss_index.bin")
                refresh_needed["faiss_index"] = True

        return refresh_needed

    except Exception as e:
        logger.error(f"Error checking file modifications: {e}")
        return {"knowledge_base": True, "faiss_index": True}

def delete_file_if_exists(file_path):
    """Delete a file if it exists"""
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
            logger.info(f"Deleted: {file_path}")
        except Exception as e:
            logger.error(f"Error deleting {file_path}: {e}")

# === PDF Extraction ===
def extract_pdf_text(pdf_path):
    try:
        text = ""
        with fitz.open(pdf_path) as pdf:
            for page in pdf:
                text += page.get_text()
        return text
    except Exception as e:
        logger.error(f"Error extracting PDF text: {e}")
        return

# === Save/Load Knowledge Base ===
def save_knowledge_base(knowledge_base, file_path=KNOWLEDGE_BASE_FILE):
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(knowledge_base, f)
        logger.info(f"Saved knowledge base to {file_path}")
    except Exception as e:
        logger.error(f"Error saving knowledge base: {e}")

def load_knowledge_base(file_path=KNOWLEDGE_BASE_FILE):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        logger.info(f"No knowledge base found at {file_path}")
        return None
    except Exception as e:
        logger.error(f"Error loading knowledge base: {e}")
        return None

# === Save/Load Embeddings ===
def save_embeddings(embeddings, file_path=EMBEDDINGS_FILE):
    try:
        with open(file_path, "wb") as f:
            pickle.dump(embeddings, f)
        logger.info(f"Saved embeddings to {file_path}")
    except Exception as e:
        logger.error(f"Error saving embeddings: {e}")

def load_embeddings(file_path=EMBEDDINGS_FILE):
    try:
        with open(file_path, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        logger.info(f"No embeddings found at {file_path}")
        return None
    except Exception as e:
        logger.error(f"Error loading embeddings: {e}")
        return None

# === SQLite Cache Setup ===
# def get_db_connection():
#     conn = sqlite3.connect(CACHE_DB, check_same_thread=False)
#     conn.execute("CREATE TABLE IF NOT EXISTS cache (query TEXT PRIMARY KEY, response TEXT)")
#     return conn

# def check_cache(query):
#     try:
#         conn = get_db_connection()
#         cursor = conn.cursor()
#         cursor.execute("SELECT response FROM cache WHERE query = ?", (query,))
#         result = cursor.fetchone()
#         conn.close()
#         return result[0] if result else None
#     except Exception as e:
#         logger.error(f"Error checking cache: {e}")
#         return None

# def save_to_cache(query, response):
#     try:
#         conn = get_db_connection()
#         cursor = conn.cursor()
#         cursor.execute("INSERT OR REPLACE INTO cache (query, response) VALUES (?, ?)", (query, response))
#         conn.commit()
#         conn.close()
#         logger.info(f"Cached response for query: {query}")
#     except Exception as e:
#         logger.error(f"Error saving to cache: {e}")

def chunk_text_with_spacy(text, max_tokens=100):
    doc = nlp(text)
    sentences = [sent.text.strip() for sent in doc.sents]

    chunks = []
    current_chunk = []
    token_count = 0

    for sentence in sentences:
        sentence_tokens = len(sentence.split())
        if token_count + sentence_tokens > max_tokens:
            chunks.append(" ".join(current_chunk))
            current_chunk = [sentence]
            token_count = sentence_tokens
        else:
            current_chunk.append(sentence)
            token_count += sentence_tokens

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks

def extract_pdf_text(pdf_path: str) -> str:
    text = ""
    with fitz.open(pdf_path) as doc:
        for page in doc:
            text += page.get_text() + "\n"
    return text.strip()

# === FAISS Index Management ===
def save_faiss_index(index, file_path=FAISS_INDEX_FILE):
    try:
        faiss.write_index(index, file_path)
        logger.info(f"Saved FAISS index to {file_path}")
    except Exception as e:
        logger.error(f"Error saving FAISS index: {e}")

def load_faiss_index(file_path=FAISS_INDEX_FILE):
    try:
        if os.path.exists(file_path):
            return faiss.read_index(file_path)
        return None
    except Exception as e:
        logger.error(f"Error loading FAISS index: {e}")
        return None

# === Initialize Knowledge Base and FAISS Index ===
def initialize_system():
    """Initialize or refresh the knowledge base and FAISS index"""
    refresh_needed = check_files_status()
    knowledge_base = None
    faiss_index = None

    if refresh_needed["knowledge_base"]:
        # Create new knowledge base
        pdf_text = extract_pdf_text(PDF_PATH)
        if not pdf_text:
            logger.error("Failed to extract text from PDF")
            return None, None
            
        chunks = chunk_text_with_spacy(pdf_text, max_tokens=100)
        knowledge_base = [{"content": chunk} for chunk in chunks if chunk.strip()]
        save_knowledge_base(knowledge_base)
    else:
        knowledge_base = load_knowledge_base()

    if refresh_needed["faiss_index"]:
        if not knowledge_base:
            knowledge_base = load_knowledge_base()
            
        if knowledge_base:
            # Create FAISS index
            try:
                embeddings = model.encode([section["content"] for section in knowledge_base], show_progress_bar=True)
                dimension = embeddings.shape[1]
                faiss_index = faiss.IndexFlatL2(dimension)
                faiss_index.add(embeddings.astype('float32'))
                save_faiss_index(faiss_index)
            except Exception as e:
                logger.error(f"Error creating FAISS index: {e}")
                return None, None
    else:
        faiss_index = load_faiss_index()

    if knowledge_base is None or faiss_index is None:
        return None, None

    return knowledge_base, faiss_index

# Initialize the system
model = SentenceTransformer('BAAI/bge-large-en-v1.5')
knowledge_base, faiss_index = initialize_system()

if knowledge_base is None or faiss_index is None:
    logger.error("Failed to initialize system")
    raise RuntimeError("Failed to initialize knowledge base and FAISS index")

pdf_sections = [section["content"] for section in knowledge_base]

def normalize_query(query):
    return query.strip().lower()

def get_relevant_section(query, k=1):
    try:
        query_embedding = model.encode([query])[0]
        query_embedding = query_embedding.reshape(1, -1).astype('float32')
        
        # Search using FAISS
        distances, indices = faiss_index.search(query_embedding, k)
        
        # Get the most relevant section
        best_idx = indices[0][0]
        return pdf_sections[best_idx], distances[0][0]
    except Exception as e:
        logger.error(f"Error retrieving relevant section: {e}")
        return "", float('inf')

async def initialize():
    """Async wrapper for system initialization."""
    try:
        logger.info("Initializing general query system...")
        initialize_system()
        logger.info("General query system initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing general query system: {e}")
        raise
 