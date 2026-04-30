import os
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from ingest import extract_and_chunk_pdf

# 1. Load a fast, free local embedding model instead of OpenAI
print("Loading local embedding model (this takes a few seconds the first time)...")
model = SentenceTransformer('all-MiniLM-L6-v2')

# MiniLM creates vectors with 384 dimensions (OpenAI's was 1536)
VECTOR_DIMENSION = 384 

def get_embedding(text: str) -> np.ndarray:
    """Uses the local model to convert text into a vector."""
    # sentence-transformers natively outputs the numpy array we need
    return model.encode(text)

def create_and_save_vector_db(pdf_path: str, db_name: str = "local_db"):
    """Extracts text, gets embeddings, and saves to FAISS."""
    
    chunks = extract_and_chunk_pdf(pdf_path)
    if not chunks:
        print("No chunks to process. Exiting.")
        return

    print(f"Generating local embeddings for {len(chunks)} chunks... (Cost: $0.00)")
    
    # Initialize an empty FAISS index
    index = faiss.IndexFlatL2(VECTOR_DIMENSION)
    metadata_store = []
    
    for i, chunk in enumerate(chunks):
        # Get the embedding from our local model
        vector = get_embedding(chunk["text"])
        
        # Reshape for FAISS: (1, dimension) and ensure float32
        vector_np = np.array([vector]).astype('float32')
        
        # Add to FAISS
        index.add(vector_np)
        
        # Save metadata
        metadata_store.append({
            "chunk_id": i,
            "text": chunk["text"],
            "metadata": chunk["metadata"]
        })
        
    # Save to disk
    faiss.write_index(index, f"{db_name}.index")
    with open(f"{db_name}_meta.json", "w") as f:
        json.dump(metadata_store, f)
        
    print(f"Success! Saved FAISS index to {db_name}.index and metadata to {db_name}_meta.json")

# --- Run the Script ---
if __name__ == "__main__":
    create_and_save_vector_db("sample.pdf")