import os
import shutil
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import our custom RAG functions
from database import create_and_save_vector_db
from answer import generate_answer

# Initialize the server
app = FastAPI(
    title="AI Document Analyzer API",
    description="A production-grade RAG API using local embeddings and Groq LLMs.",
    version="1.0.0"
)

# Enable CORS (Allows a web frontend to talk to this API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Data Models ---
class QueryRequest(BaseModel):
    question: str
    k: int = 3

# --- Endpoints ---

@app.get("/")
def health_check():
    """Verifies the server is running."""
    return {"status": "healthy", "message": "API is live."}

@app.post("/upload")
async def upload_document(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    """
    Uploads a PDF, saves it, and processes embeddings in the background.
    """
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    # Create a directory for uploads if it doesn't exist
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, file.filename)

    # Save the uploaded file to disk
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not save file: {e}")

    # Fire off the heavy FAISS embedding process in the background
    background_tasks.add_task(create_and_save_vector_db, file_path)

    return {
        "status": "success", 
        "message": f"'{file.filename}' uploaded successfully. Processing embeddings in the background."
    }

@app.post("/ask")
def ask_question(payload: QueryRequest):
    """
    Accepts a question, retrieves context from FAISS, and queries the LLM.
    """
    try:
        # Run our answer generation function
        answer = generate_answer(query=payload.question, k=payload.k)
        
        return {
            "status": "success",
            "question": payload.question,
            "answer": answer
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))