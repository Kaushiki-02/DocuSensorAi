import os
from dotenv import load_dotenv
from groq import Groq
from search import search_documents

# 1. Load the environment variables
load_dotenv()

# 2. Initialize the Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_answer(query: str, k: int = 3):
    """Retrieves context and generates an answer using Groq."""
    
    # Step A: Retrieve the relevant chunks using our existing search function
    results = search_documents(query, k=k)
    if not results:
        return "No relevant documents found."

    # Step B: Build the context string
    # We inject the metadata directly into the prompt so the LLM knows where the text came from
    context_parts = []
    for res in results:
        context_parts.append(
            f"Source: {res['metadata']['source']} (Page {res['metadata']['page']})\n"
            f"Text: {res['text']}"
        )
    context_string = "\n\n---\n\n".join(context_parts)

    # Step C: The "Interview-Proof" System Prompt
    # We strictly instruct the LLM not to hallucinate and to cite its sources.
    system_prompt = (
        "You are an AI assistant. Answer the user's question using ONLY the context provided below. "
        "If the answer cannot be found in the context, explicitly say: 'I do not have enough information to answer this.' "
        "Do not guess or bring in outside knowledge. "
        "Always cite the source file and page number at the end of your answer."
    )

    user_prompt = f"Context:\n{context_string}\n\nQuestion: {query}"

    try:
        # Step D: Call the LLM
        # We use Meta's Llama 3 8B model, which is incredibly fast on Groq
        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            model="llama-3.1-8b-instant", 
            temperature=0.0, # Temperature 0.0 means no creative guessing
        )
        return response.choices[0].message.content
        
    except Exception as e:
        return f"Error communicating with Groq: {e}"

# --- Run the Pipeline ---
if __name__ == "__main__":
    # Test question targeting the data in your resume
    user_question = "What are the key skills and technologies listed?"
    
    print(f"Question: {user_question}\n")
    print("Retrieving context and generating answer...\n")
    
    final_answer = generate_answer(user_question, k=3)
    
    print("--- Final Answer ---")
    print(final_answer)