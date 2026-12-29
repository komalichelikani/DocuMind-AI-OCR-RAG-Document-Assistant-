# Software Requirements Specification (SRS)
## Project: DocuMind AI

---

## 1. Introduction

### 1.1 Purpose
This document specifies the software requirements for **DocuMind AI**, an intelligent local-first document assistant. It serves as the single source of truth for developers, stakeholders, and quality assurance personnel regarding the system's capabilities, interfaces, behavior, and constraints.

### 1.2 Scope
DocuMind AI is a web-based Retrieval-Augmented Generation (RAG) tool. The application enables users to upload scanned PDFs and images, extract text using Optical Character Recognition (OCR), index content in a local vector database, and perform semantic search and grounded question-answering using local LLM models (e.g. Llama 3.1, Qwen 2.5) via Ollama.

### 1.3 Definitions, Acronyms, and Abbreviations
- **OCR**: Optical Character Recognition
- **RAG**: Retrieval-Augmented Generation
- **LLM**: Large Language Model
- **Vector DB**: Vector Database (using FAISS)
- **L2 Distance**: Euclidean distance metric used for vector similarity ranking
- **VDB**: Vector Database
- **SRS**: Software Requirements Specification

---

## 2. Overall Description

### 2.1 Product Perspective
DocuMind AI operates as a self-contained, containerized application composed of:
1. **Frontend**: A React-based Single Page Application (SPA) styled with Tailwind CSS.
2. **Backend**: A FastAPI server running Python 3.11/3.13.
3. **LLM Runner**: A locally running Ollama instance accessed over HTTP.
4. **Vector Store**: A local file-based FAISS index.

### 2.2 Product Functions
- Ingest and process documents (PDFs, JPGs, PNGs).
- Run optical character recognition on scanned pages.
- Normalize and preprocess raw text.
- Chunk text with overlaps and embed using sentence-transformers.
- Perform semantic similarity searches.
- Construct prompts containing chat history and context.
- Query local LLMs and return answers with matching source citations.
- Reset the database index and clear uploads.

### 2.3 User Classes and Characteristics
- **General User**: Requires no technical background. Needs a simple drag-and-drop interface and standard chat window to query files.
- **Developer/Administrator**: Installs the system, configures port routing, and manages local model parameters.

### 2.4 Operating Environment
- **Client Web Browser**: Chrome, Edge, Safari, Firefox (modern versions).
- **Backend OS**: Windows, Linux, or macOS.
- **Docker environment**: Support for Docker and Docker Compose (V3+).
- **LLM Engine**: Ollama daemon active on `http://localhost:11434` or configured endpoint.

---

## 3. System Features

### 3.1 Document Ingestion & Storage
- **Description**: The system must allow users to upload multiple files.
- **Functional Requirements**:
  - Accept `.pdf`, `.jpg`, `.jpeg`, and `.png` extensions.
  - Limit file size to 20MB per upload.
  - Save uploads to a persistent local folder `/app/uploads`.

### 3.2 Hybrid Text Extraction & OCR
- **Description**: The backend must extract text from uploaded files using the most accurate method available.
- **Functional Requirements**:
  - Run **PyMuPDF** to extract native text from digitally created PDFs.
  - If a PDF page contains fewer than 50 characters, render it to a 150 DPI image.
  - Ingest images/scans and execute **PaddleOCR** (primary) or **EasyOCR** (fallback) to extract text.
  - Compute individual bounding-box confidence scores and output an overall document confidence average.

### 3.3 Text Processing & Vector Indexing
- **Description**: Clean text, segment into overlapping chunks, generate embeddings, and write to a vector store.
- **Functional Requirements**:
  - Preprocess text to collapse consecutive white spaces, tabs, and multi-line breaks.
  - Chunk cleaned text using a word-count-based recursive splitter (Size: 500 words, Overlap: 100 words).
  - Embed chunks using the `sentence-transformers/all-MiniLM-L6-v2` model.
  - Store vectors and chunk metadata (source file, page, OCR method, confidence score) in a local FAISS index.

### 3.4 Conversational Retrieval-Augmented Generation (RAG)
- **Description**: Provide answer generation based on user questions.
- **Functional Requirements**:
  - Search FAISS index for top $K=5$ most relevant chunks.
  - Convert FAISS squared L2 distance output to Cosine Similarity score.
  - Build prompt incorporating system instructions, conversation history, retrieved text blocks, and the user query.
  - Query local Ollama service, passing temperature parameters (`temp = 0.2` default).
  - Return LLM output along with formatted document source citations (matching score, file name, page, and chunk excerpt).

---

## 4. External Interface Requirements

### 4.1 User Interfaces
- **Sidebar Panel**: Displays connection health, list of indexed documents (size, page count, OCR confidence), LLM configuration inputs (url, model name), and a database purge button.
- **Upload Zone**: A drag-and-drop box displaying real-time files in progress.
- **Chat Window**: Renders a thread of user and assistant bubbles (with custom markdown parsing), typing indicators, and expandable citations boxes.

### 4.2 Software Interfaces
- **FastAPI**: Serves REST endpoints over HTTP port `8000`.
- **Ollama REST API**: Integrates via `/api/chat` and `/api/tags` endpoints over port `11434`.

---

## 5. Non-Functional Requirements

### 5.1 Performance
- **Ingestion Latency**: Digital PDF pages must process within 0.5 seconds. Scanned OCR pages should process within 2-5 seconds per page (hardware-dependent).
- **Retrieval Latency**: Vector similarity search must respond in under 100ms.
- **LLM Latency**: Time to First Token (TTFT) is dependent on local GPU/CPU execution; the backend handles timeouts of up to 60 seconds.

### 5.2 Security
- **Local Isolation**: All files, embeddings, indexes, and LLM processing must remain strictly on the host environment (no external cloud APIs).
- **Sanitization**: All HTML tags in user questions and OCR extractions are escaped before markdown injection to prevent Cross-Site Scripting (XSS).

### 5.3 Reliability & Fault Tolerance
- **OCR Failover**: If PaddleOCR fails or is missing, EasyOCR must take over. If both fail, the pipeline falls back to text extraction, printing warning statements.
- **Ollama Failover**: The frontend checks connectivity via `/api/health` and alerts the user if the Ollama daemon is unreachable.
