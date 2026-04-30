# DocuSensor AI: Enterprise Document Intelligence 🧠

A production-grade Retrieval-Augmented Generation (RAG) system built with FastAPI, React, and local vector embeddings. This application allows users to upload PDF documents and interrogate them using advanced LLMs with strict, zero-hallucination source citations.

## 🏗️ Architecture & Engineering Highlights

*   **100% Local, Privacy-First Embeddings:** Replaced paid APIs with local HuggingFace sentence transformers (`all-MiniLM-L6-v2`) and FAISS vector databases for zero-cost, offline semantic search.
*   **Asynchronous Processing:** Engineered non-blocking FastAPI endpoints utilizing `BackgroundTasks` to ensure heavy PDF extraction and chunking do not block the main thread or degrade user experience.
*   **Intelligent Token Chunking:** Implemented precise token-based text splitting (using `tiktoken` and `pdfplumber`) with sliding window overlaps to preserve semantic context across chunk boundaries.
*   **Zero-Hallucination Generation:** Utilized strict prompt engineering with Meta's Llama 3.1 (via Groq LPUs for sub-second inference) to force deterministic answers and exact page-number citations.
*   **Modern Microservice Deployment:** Fully containerized architecture using Docker Compose, featuring a multi-stage frontend build utilizing Nginx for static asset serving.

## 🛠️ Tech Stack

*   **Frontend:** React, TypeScript, Tailwind CSS v4, Lucide Icons, Vite
*   **Backend:** Python, FastAPI, Uvicorn, Pydantic
*   **AI/ML:** FAISS, HuggingFace (`sentence-transformers`), Groq API (Llama 3.1)
*   **Infrastructure:** Docker, Docker Compose, Nginx

## 🚀 Quick Start

### 1. Prerequisites
Ensure you have [Docker](https://www.docker.com/) and Docker Compose installed on your machine. You will also need a free [Groq API Key](https://console.groq.com/).

### 2. Environment Setup
Clone the repository and create a `.env` file in the root directory:
```bash
git clone [https://github.com/yourusername/DocuSensor-Ai.git](https://github.com/yourusername/DocuSensor-Ai.git)
cd DocuSensor-Ai