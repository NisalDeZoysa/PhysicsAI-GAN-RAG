# ============================================
# utils.py
# ============================================
import json
import os
from pathlib import Path
import torch
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
import chromadb
from typing import Dict

load_dotenv()

PERSIST_ROOT = "chroma_storage_subjects"
PROCESSED_LOG = "processed_subjects.json"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

def get_embeddings_model():
    """Load the sentence transformer model"""
    return SentenceTransformer("sentence-transformers/all-mpnet-base-v2", device=DEVICE)

def load_collections():
    """Load all subject collections from ChromaDB"""
    log_path = Path(PERSIST_ROOT) / PROCESSED_LOG
    if not log_path.exists():
        raise FileNotFoundError(f"{PROCESSED_LOG} not found in {PERSIST_ROOT}")
    
    with open(log_path, "r") as f:
        processed = json.load(f)
    
    # Initialize ChromaDB client
    client = chromadb.PersistentClient(path=PERSIST_ROOT)
    
    # Load embedding model
    embeddings_model = get_embeddings_model()
    
    collections = {}
    for subject_name in processed.keys():
        try:
            collection = client.get_collection(name=subject_name)
            collections[subject_name] = {
                'collection': collection,
                'model': embeddings_model
            }
            print(f"Loaded collection: {subject_name}")
        except Exception as e:
            print(f"Warning: Could not load collection {subject_name}: {e}")
    
    return collections