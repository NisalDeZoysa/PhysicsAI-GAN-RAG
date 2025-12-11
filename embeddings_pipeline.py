import os
import uuid
import fitz  # PyMuPDF
import torch
import logging
import json
import chromadb
from pathlib import Path
from datetime import datetime
from typing import List, Tuple
from sentence_transformers import SentenceTransformer

# -----------------------
# Config
# -----------------------
PROCESSED_LOG = "processed_subjects.json"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 50

# -----------------------
# Custom Text Splitter for Large Paragraphs
# -----------------------
class SimpleTextSplitter:
    """Simple text splitter for breaking large paragraphs"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def split_text(self, text: str) -> List[str]:
        """Split text into chunks"""
        if len(text) <= self.chunk_size:
            return [text]
        
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + self.chunk_size
            
            # Try to break at sentence boundary
            if end < text_length:
                # Look for period followed by space
                last_period = text.rfind('. ', start, end)
                if last_period != -1 and last_period > start + self.chunk_size // 2:
                    end = last_period + 1
            
            chunks.append(text[start:end].strip())
            start = end - self.chunk_overlap
        
        return chunks

# -----------------------
# PDF Text Extraction
# -----------------------
def extract_text_from_pdf(pdf_path: str) -> List[Tuple[int, str]]:
    """Extract text from PDF page by page using PyMuPDF."""
    try:
        doc = fitz.open(pdf_path)
        text_pages = []
        for page_num, page in enumerate(doc, start=1):
            text = (page.get_text("text") or "").strip()
            if text:
                text_pages.append((page_num, text))
        doc.close()
        return text_pages
    except Exception as e:
        logging.error(f"Error extracting text from {pdf_path}: {e}")
        return []

# -----------------------
# PDF Processing (Paragraph-Based Chunking)
# -----------------------
def process_pdf(pdf_path: str, unit_name: str, subject_name: str, 
                min_paragraph_length: int = 50, max_paragraph_length: int = 1000):
    """
    Convert one PDF → chunks + metadata + ids using paragraph-based chunking.
    min_paragraph_length: skip tiny paragraphs
    max_paragraph_length: if paragraph is too big, split it further
    """
    pages = extract_text_from_pdf(pdf_path)
    doc_id = uuid.uuid5(uuid.NAMESPACE_URL, Path(pdf_path).resolve().as_uri()).hex
    upload_date = datetime.now().strftime("%Y-%m-%d")

    chunks, metadatas, ids = [], [], []

    for page_num, text in pages:
        # Split by double newlines to get paragraphs
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        
        for i, paragraph in enumerate(paragraphs):
            # Skip tiny paragraphs
            if len(paragraph) < min_paragraph_length:
                continue

            # Further split large paragraphs
            if len(paragraph) > max_paragraph_length:
                splitter = SimpleTextSplitter(chunk_size=max_paragraph_length, chunk_overlap=CHUNK_OVERLAP)
                sub_chunks = splitter.split_text(paragraph)
            else:
                sub_chunks = [paragraph]

            for j, chunk in enumerate(sub_chunks):
                chunks.append(chunk)
                metadatas.append({
                    "source": Path(pdf_path).name,
                    "path": str(Path(pdf_path).resolve()),
                    "subject": subject_name,
                    "unit": unit_name,
                    "page": page_num,
                    "chunk_id": f"{i}-{j}",
                    "document_id": doc_id,
                    "upload_date": upload_date
                })
                ids.append(f"{doc_id}-p{page_num}-c{i}-{j}")

    return chunks, metadatas, ids

# -----------------------
# Collection Builder
# -----------------------
def build_subject_collection(subject_dir: str, persist_dir: str, subject_name: str):
    """Process all PDFs from all units in a subject into one collection"""
    
    # Get all unit folders
    unit_folders = [os.path.join(subject_dir, f) for f in os.listdir(subject_dir) 
                   if os.path.isdir(os.path.join(subject_dir, f))]
    
    if not unit_folders:
        logging.warning(f"No unit folders found in {subject_dir}")
        return
    
    # Setup embeddings model
    device = "cuda" if torch.cuda.is_available() else "cpu"
    logging.info(f"Using device: {device}")
    model = SentenceTransformer("sentence-transformers/all-mpnet-base-v2", device=device)
    
    # Initialize ChromaDB client
    client = chromadb.PersistentClient(path=persist_dir)
    
    # Get or create collection
    try:
        collection = client.get_collection(name=subject_name)
        logging.info(f"Using existing collection: {subject_name}")
    except:
        collection = client.create_collection(name=subject_name)
        logging.info(f"Created new collection: {subject_name}")
    
    all_chunks, all_metas, all_ids = [], [], []
    
    # Process each unit
    for unit_folder in unit_folders:
        unit_name = Path(unit_folder).name
        logging.info(f"Processing {subject_name} - {unit_name}")
        
        # Get all PDFs in this unit
        pdf_files = [os.path.join(unit_folder, f) for f in os.listdir(unit_folder) 
                    if f.lower().endswith(".pdf")]
        
        for pdf_path in pdf_files:
            chunks, metas, ids = process_pdf(pdf_path, unit_name, subject_name)
            all_chunks.extend(chunks)
            all_metas.extend(metas)
            all_ids.extend(ids)
            logging.info(f"  ✓ Processed {Path(pdf_path).name}: {len(chunks)} chunks")
    
    # Generate embeddings and add to collection
    if all_chunks:
        logging.info(f"Generating embeddings for {len(all_chunks)} chunks...")
        embeddings = model.encode(all_chunks, show_progress_bar=True, convert_to_numpy=True)
        
        # Add to ChromaDB in batches (ChromaDB can have issues with large batches)
        batch_size = 500
        for i in range(0, len(all_chunks), batch_size):
            end_idx = min(i + batch_size, len(all_chunks))
            collection.add(
                embeddings=embeddings[i:end_idx].tolist(),
                documents=all_chunks[i:end_idx],
                metadatas=all_metas[i:end_idx],
                ids=all_ids[i:end_idx]
            )
            logging.info(f"  Added batch {i//batch_size + 1}: {end_idx}/{len(all_chunks)} chunks")
        
        logging.info(f"✅ Added {len(all_chunks)} total chunks to collection: {subject_name}")
    else:
        logging.warning(f"No chunks generated for {subject_name}")

# -----------------------
# Master Runner
# -----------------------
def load_processed_log(persist_root: str) -> dict:
    log_path = Path(persist_root) / PROCESSED_LOG
    if log_path.exists():
        with open(log_path, "r") as f:
            return json.load(f)
    return {}

def save_processed_log(persist_root: str, data: dict):
    os.makedirs(persist_root, exist_ok=True)
    log_path = Path(persist_root) / PROCESSED_LOG
    with open(log_path, "w") as f:
        json.dump(data, f, indent=2)

def process_all_subjects(base_folder: str, persist_root: str):
    """Iterate over subjects and build one collection per subject"""
    processed = load_processed_log(persist_root)
    
    # Expected subjects
    subjects = ["Physics", "Chemistry", "Biology"]
    
    for subject_name in subjects:
        subject_path = os.path.join(base_folder, subject_name)
        
        if not os.path.exists(subject_path):
            logging.warning(f"Subject folder not found: {subject_path}")
            continue
        
        if not os.path.isdir(subject_path):
            continue
        
        # Check if already processed
        if subject_name in processed:
            logging.info(f"Skipping already processed subject: {subject_name}")
            continue
        
        logging.info(f"\n{'='*60}")
        logging.info(f"Processing Subject: {subject_name}")
        logging.info(f"{'='*60}")
        
        build_subject_collection(subject_path, persist_root, subject_name)
        processed[subject_name] = {
            "processed": True,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        save_processed_log(persist_root, processed)

# -----------------------
# Main
# -----------------------
if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    base_folder = "Subjects"
    persist_root = "chroma_storage_subjects"
    
    logging.info("Starting A/L Science Subjects RAG Embedding Process")
    logging.info(f"Paragraph-based chunking with max size: {CHUNK_SIZE}")
    logging.info(f"Base Folder: {base_folder}")
    logging.info(f"Storage: {persist_root}\n")
    
    process_all_subjects(base_folder, persist_root)
    logging.info("\n✅ Finished embedding all subjects into ChromaDB")