import pdfplumber
import tiktoken
import os

def extract_and_chunk_pdf(file_path: str, chunk_size: int = 500, overlap: int = 100) -> list:
    """
    Extracts text from a PDF and splits it into overlapping token-based chunks.
    """
    # Initialize the tokenizer used by OpenAI's embedding models
    tokenizer = tiktoken.get_encoding("cl100k_base")
    
    chunks_with_metadata = []
    file_name = os.path.basename(file_path)
    
    print(f"Processing: {file_name}...")

    try:
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages, start=1):
                text = page.extract_text()
                
                # Skip empty pages (images, blank pages)
                if not text or not text.strip():
                    continue
                    
                # Convert the page text into an array of tokens
                tokens = tokenizer.encode(text)
                
                # Slide a window across the tokens to create overlapping chunks
                step = chunk_size - overlap
                for i in range(0, len(tokens), step):
                    # Grab a slice of tokens
                    chunk_tokens = tokens[i : i + chunk_size]
                    
                    # Convert tokens back into readable text
                    chunk_text = tokenizer.decode(chunk_tokens)
                    
                    # Append the chunk along with its crucial metadata
                    chunks_with_metadata.append({
                        "text": chunk_text,
                        "metadata": {
                            "source": file_name,
                            "page": page_num
                        }
                    })
                    
        print(f"Successfully created {len(chunks_with_metadata)} chunks from {file_name}.")
        return chunks_with_metadata

    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return []

# --- Testing the Pipeline ---
if __name__ == "__main__":
    # Point this to a sample PDF on your machine
    sample_pdf = "sample.pdf" 
    
    if os.path.exists(sample_pdf):
        chunks = extract_and_chunk_pdf(sample_pdf, chunk_size=500, overlap=100)
        
        # Print the first chunk to verify text and metadata
        if chunks:
            print("\n--- First Chunk Preview ---")
            print(f"Metadata: {chunks[0]['metadata']}")
            print(f"Text snippet: {chunks[0]['text'][:200]}...")
    else:
        print(f"Please place a file named '{sample_pdf}' in the same directory to test.")