# Production-Grade RAG Application

An end-to-end, event-driven Retrieval-Augmented Generation (RAG) pipeline built with **FastAPI**, **Inngest**, **Qdrant**, **Google Gemini API**, and **Streamlit**. The system ingests PDF documents, chunks and embeds their content into a vector database, and answers user queries strictly grounded in the retrieved context.

---

## Architecture & Workflow

The application decouples heavy document ingestion and LLM inference from the user interface using background event orchestration:

1. **PDF Ingestion (`rag/ingest_pdf`)**:
   - Triggered when a user uploads a PDF via Streamlit (or invokes the event in Inngest).
   - **Step 1 (`load-and-chunk`)**: Parses the PDF and splits the text into overlapping chunks (`data_loader.py`).
   - **Step 2 (`embed-and-upsert`)**: Generates 768-dimensional vector embeddings using `gemini-embedding-001` and upserts deterministic UUIDv5 points into Qdrant (`vector_db.py`).
   - **Reliability Controls**: Configured with Inngest **throttling** (max 2 runs/minute) and **rate limiting** (1 ingestion per 4 hours per `source_id`) to prevent duplicate processing and API quota exhaustion.

2. **RAG Query Pipeline (`rag/query_pdf_ai`)**:
   - **Step 1 (`embed-and-search`)**: Embeds the user's question and retrieves the top-$k$ most relevant chunks from Qdrant via cosine similarity (`query_points`).
   - **Step 2 (`llm-answer`)**: Sends the retrieved context and question to `gemini-3.5-flash-lite` with low temperature (`0.2`) and strict grounding instructions, returning the answer alongside source citations.

---

## Tech Stack

- **Language & Package Management**: Python 3.12+, [`uv`](https://docs.astral.sh/uv/)
- **Backend API**: FastAPI, Uvicorn, Pydantic v2
- **Workflow Orchestration**: Inngest (step-level retries, observability, throttling & rate limiting)
- **Vector Database**: Qdrant (Docker)
- **AI Models (`google-genai`)**:
  - Embeddings: `gemini-embedding-001` (768 dimensions)
  - Inference: `gemini-3.5-flash-lite`
- **Frontend**: Streamlit

---

## Project Structure

```text
production-grade-rag-app/
├── qdrant_storage/      # Local persistent storage volume for Qdrant (ignored by Git)
├── .env                 # Environment variables (ignored by Git)
├── .gitignore           # Git ignore rules
├── .python-version      # Pinned Python version for uv
├── custom_types.py      # Pydantic models for typed Inngest step outputs
├── data_loader.py       # PDF parsing, text chunking, and Gemini embedding logic
├── main.py              # FastAPI app and Inngest workflows (ingest & query)
├── pyproject.toml       # Project dependencies managed with uv
├── README.md            # Project documentation
├── streamlit_app.py     # Web UI for uploading PDFs and asking questions
├── uv.lock              # Locked dependency versions
└── vector_db.py         # Qdrant client wrapper (collection setup, upsert, query_points)

```

---

## Getting Started

### Prerequisites

- **Python 3.12+** and **[`uv`](https://docs.astral.sh/uv/)** installed
- **Docker Desktop** running
- **Node.js / `npx`** (for running the Inngest Dev Server)
- A **Google Gemini API Key** from [Google AI Studio](https://aistudio.google.com/)

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/cristianasilviaB/production-grade-rag-app.git
cd production-grade-rag-app
uv sync
```

### 2. Configure Environment Variables

Create a `.env` file in the root directory:

```env
GEMINI_API_KEY=your_google_gemini_api_key_here
```

---

## Running the Application

Because the system uses decoupled event orchestration, run the **4 services** concurrently in separate terminals:

### Terminal 1 — Qdrant Vector Database (Docker)
First-time setup:
```powershell
docker run -d --name qdrant -p 6333:6333 -v "${PWD}/qdrant_storage:/qdrant/storage" qdrant/qdrant
```
Subsequent runs:
```powershell
docker start qdrant
```
- Qdrant Dashboard: `http://localhost:6333/dashboard`

### Terminal 2 — FastAPI Backend
```powershell
uv run uvicorn main:app --reload
```
- API Endpoint: `http://127.0.0.1:8000`

### Terminal 3 — Inngest Dev Server
```powershell
npx inngest-cli@latest dev -u http://127.0.0.1:8000/api/inngest --no-discovery
```
- Inngest Dashboard: `http://localhost:8288`

### Terminal 4 — Streamlit Frontend
```powershell
uv run streamlit run streamlit_app.py
```
- Web Interface: `http://localhost:8501`

---

## Usage

1. Open the Streamlit UI at **`http://localhost:8501`**.
2. Under **Upload a PDF to Ingest**, select a PDF file. Wait a few seconds for the `RAG: Ingest PDF` run to complete in Inngest (`http://localhost:8288`).
3. Under **Ask a Question About Your PDFs**, enter your question and set the number of chunks (`top_k`) to retrieve.
4. View the generated response along with the list of source documents used.