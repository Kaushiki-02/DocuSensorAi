import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# 1. Load the exact same local model we used for ingestion
model = SentenceTransformer('all-MiniLM-L6-v2')

def load_db(db_name: str = "local_db"):
    """Loads the FAISS index and the metadata JSON."""
    try:
        index = faiss.read_index(f"{db_name}.index")
        with open(f"{db_name}_meta.json", "r") as f:
            metadata_store = json.load(f)
        return index, metadata_store
    except Exception as e:
        print(f"Error loading database: {e}")
        return None, None

def search_documents(query: str, k: int = 3):
    """Searches the vector database for chunks most similar to the query."""
    index, metadata_store = load_db()
    if index is None:
        return []

    # 2. Convert the user's text question into a vector
    query_vector = model.encode(query)
    
    # 3. Reshape for FAISS: (1, dimension)
    query_vector_np = np.array([query_vector]).astype('float32')
    
    # 4. Perform the actual similarity search
    # FAISS returns two arrays: 'distances' (how close they are) and 'indices' (the chunk IDs)
    distances, indices = index.search(query_vector_np, k)
    
    # 5. Map the results back to human-readable text
    results = []
    for i, idx in enumerate(indices[0]):
        # FAISS returns -1 if it can't find enough matches
        if idx == -1:
            continue
            
        match = metadata_store[idx]
        results.append({
            "distance": float(distances[0][i]),
            "text": match["text"],
            "metadata": match["metadata"]
        })
        
    return results

# --- Run the Search ---
if __name__ == "__main__":
    # Feel free to change this question to match something specific in your resume
    user_question = "What are the key skills and technologies listed?"
    
    print(f"Searching for: '{user_question}'\n")
    
    top_results = search_documents(user_question, k=2)
    
    for i, result in enumerate(top_results, start=1):
        print(f"--- Result {i} ---")
        print(f"Distance Score: {result['distance']:.4f} (Lower is closer)")
        print(f"Source: {result['metadata']['source']} (Page {result['metadata']['page']})")
        print(f"Text Snippet: {result['text'][:200]}...\n")