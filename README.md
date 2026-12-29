# DocuMind AI — OCR + RAG Document Assistant

DocuMind AI is a production-ready, intelligence-driven Document Assistant that allows users to upload scanned PDFs, invoices, handwritten forms, reports, and images, extract text using a robust multi-engine OCR pipeline, index content dynamically into a local vector database, and perform semantic Q&A using locally-hosted Large Language Models (LLMs) through Retrieval-Augmented Generation (RAG).

---

## 🛠️ Architecture Diagram

```mermaid
flowchart TD
    subgraph Frontend [Vite + React Client]
        UI[Chat Interface / Upload Zone]
    end

    subgraph Backend [FastAPI Server]
        API[API Router /api]
        OCR[OCR Engine Layer]
        Clean[Text Preprocessor]
        Split[Recursive Word Splitter]
        Embed[sentence-transformers]
        VDB[(FAISS Local Store)]
        Orch[RAG Orchestrator]
    end

    subgraph LLM [Local Service]
        Ollama[Ollama Instance]
    end

    %% Upload Flow
    UI -->|1. Upload files| API
    API -->|2. Extract pages| OCR
    OCR -->|PaddleOCR / EasyOCR| Clean
    Clean -->|3. Clean text| Split
    Split -->|4. Chunk 500 words| Embed
    Embed -->|5. Vectorize| VDB

    %% Query Flow
    UI -->|6. Ask Question| API
    API -->|7. Retrieve Context| Orch
    VDB -->|8. Fetch Top-5| Orch
    Orch -->|9. Construct Prompt| Ollama
    Ollama -->|10. Grounded Answer| Orch
    Orch -->|11. Response + Citations| UI
```

---

## ✨ Features

- **Multi-Format Ingestion**: Upload `.pdf`, `.jpg`, `.jpeg`, and `.png` files.
- **Intelligent Hybrid PDF Extraction**: Digitally-born PDF pages have text extracted natively at 100% speed and accuracy, while scanned pages are automatically rendered as high-res images and processed via OCR.
- **Dual-Engine OCR Pipeline**: Runs **PaddleOCR** as the primary OCR engine, falling back automatically to **EasyOCR** if needed. Includes a warning fallback mode to ensure deployment doesn't crash on standard CPU environments.
- **Text Normalization**: Filters out control characters, collapses excessive spacing, and sanitizes OCR noise.
- **Word-Count-Based Chunking**: Generates semantic overlapping chunks (~500 words per chunk, 100 word overlap) to preserve contextual boundaries.
- **Local Embedding Vectorization**: Encodes chunks locally using `sentence-transformers/all-MiniLM-L6-v2`.
- **High-Performance Vector DB**: Indexes vectors locally in a **FAISS** CPU-based index.
- **Score Normalization**: Maps raw FAISS L2 Euclidean distances mathematically into [0, 1] Cosine Similarity percentages.
- **Interactive Conversational UI**: Features a modern dark glassmorphism dashboard, dynamic file upload monitors, local Ollama configuration, and detailed collapsible citation inspector showing match scores and OCR metadata.

---

## 🔌 API Endpoints Reference

| Method | Endpoint | Description | Payload Example |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/upload` | Upload multiple files, run OCR, chunk, and write to FAISS. | Multipart Form: `files: [file1.pdf, file2.png]` |
| `POST` | `/api/chat` | Submit a prompt with conversation history. Returns response & citations. | `{ "query": "What is total?", "history": [...], "model": "llama3.1" }` |
| `GET` | `/api/documents` | Retrieve a list of all currently indexed documents. | None |
| `POST` | `/api/clear` | Clear the FAISS index and delete uploaded documents. | None |
| `GET` | `/api/health` | Get status of vector DB and connection to Ollama. | None |

---

## 🚀 Getting Started

### 📋 Prerequisites
- **Python**: Version 3.10 to 3.13 installed.
- **Node.js**: Version 20+ installed.
- **Ollama**: Installed and running locally. Pull your target model before starting:
  ```bash
  ollama pull llama3.1
  # or
  ollama pull qwen2.5
  ```

---

### 💻 Local Run Instructions

#### 1. Setup & Run the Backend
1. Open a terminal in the root workspace folder.
2. Initialize virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Launch the FastAPI server:
   ```bash
   python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
   ```
   *The Swagger interactive docs will be available at `http://localhost:8000/docs`.*

#### 2. Setup & Run the Frontend
1. Open another terminal in the `frontend` folder:
   ```bash
   cd frontend
   ```
2. Install npm packages:
   ```bash
   npm install
   ```
3. Start the Vite React development server:
   ```bash
   npm run dev
   ```
   *Access the client dashboard in your browser at `http://localhost:5173`.*

---

### 🐳 Docker Compose Deployment

To deploy DocuMind AI backend inside a container:

1. Build and launch services using Docker Compose:
   ```bash
   docker-compose up --build
   ```
2. Ensure Ollama is running on your host machine. The docker backend utilizes the alias `host.docker.internal` to route requests to Ollama on your host computer.

---

## ⚙️ Environment Variables

Customize configuration using environment variables:

| Variable | Description | Default |
| :--- | :--- | :--- |
| `OLLAMA_BASE_URL` | Base URL of local Ollama instance. | `http://localhost:11434` |
| `DEFAULT_LLM_MODEL` | Default model name to use if not specified. | `llama3.1` |
| `VITE_API_URL` | Frontend URL endpoint pointing to FastAPI backend. | `http://localhost:8000` |
