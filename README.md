# 🧠 AI Study & Career Copilot

![License](https://img.shields.io/badge/License-MIT-green)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![Backend](https://img.shields.io/badge/Backend-FastAPI-009688)
![Frontend](https://img.shields.io/badge/Frontend-React-61DAFB)
![LLM](https://img.shields.io/badge/LLM-Ollama-black)
![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)
[![Backend CI](https://github.com/tomasruano/ai-study-career-copilot/actions/workflows/ci.yml/badge.svg)](https://github.com/tomasruano/ai-study-career-copilot/actions/workflows/ci.yml)

<p align="center">
  <img width="400" alt="AI Study & Career Copilot" src="https://github.com/user-attachments/assets/e9ea2bb9-3c21-4c3f-95d2-102b7da4279f" />
</p>

A privacy-focused, local AI assistant that enables users to interact with their academic and professional documents using **Retrieval-Augmented Generation (RAG)**.

The application combines semantic search, vector retrieval, cross-encoder reranking, and local LLM inference to generate contextual answers grounded in user-uploaded documents.

> **Privacy-first:** Document processing and AI inference are designed to run locally, without requiring an external LLM API.

## 📑 Table of Contents

- [Features](#-features)
- [Interaction Modes](#-interaction-modes)
- [RAG Architecture](#-rag-architecture)
- [Tech Stack](#-tech-stack)
- [Retrieval Strategy](#-retrieval-strategy)
- [Privacy](#-privacy)
- [Installation](#-installation)
- [Example Workflow](#-example-workflow)
- [Limitations](#-limitations)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [License](#-license)

## 🚀 Features

- Upload and process multiple PDF documents.
- Ask questions using natural language.
- Retrieve semantically relevant document chunks.
- Improve retrieval relevance through cross-encoder reranking.
- Generate contextual answers using a local LLM.
- Display document citations and source pages.
- Stream AI-generated responses in real time.
- Personalize responses through different interaction modes.
- Run document processing and LLM inference locally.
- No external LLM API key required.

## 🎯 Interaction Modes

| Mode | Description |
|---|---|
| 📚 Study Mode | Provides step-by-step explanations focused on understanding concepts. |
| 📝 Exam Mode | Prioritizes concise and factual answers grounded in the available documents. |
| 💼 Career Mode | Uses academic or professional context to provide more personalized responses. |

## 🏗️ RAG Architecture

The application implements a two-stage retrieval and generation pipeline.

```mermaid
flowchart TD
    A[PDF Upload] --> B[Text Extraction]
    B --> C[Text Chunking]
    C --> D[SentenceTransformer Embeddings]
    D --> E[FAISS Vector Index]
    Q[User Question] --> R[Query Embedding]
    R --> E
    E --> F[Top 10 Candidates per Document]
    F --> G[CrossEncoder Reranking]
    G --> H[Top 5 Relevant Chunks]
    H --> I[Prompt Construction]
    Q --> I
    I --> J[Llama 3.2 3B via Ollama]
    J --> K[Streaming Response and Citations]
    K --> L[React Frontend]
```

This architecture separates **retrieval** from **generation**, allowing the language model to generate answers using relevant information from uploaded documents instead of relying exclusively on its internal knowledge.

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, Axios, React-PDF |
| Backend | FastAPI, Pydantic |
| Programming Language | Python, JavaScript |
| LLM | Llama 3.2 3B |
| Local Inference | Ollama |
| Embeddings | SentenceTransformers (`all-MiniLM-L6-v2`) |
| Reranking | CrossEncoder (`ms-marco-MiniLM-L-6-v2`) |
| Vector Search | FAISS |
| Communication | REST API + Server-Sent Events (SSE) |
| Version Control | Git & GitHub |

## 🔎 Retrieval Strategy

Instead of sending every document chunk directly to the LLM, the application implements a two-stage retrieval process.

### Stage 1: Semantic Retrieval

FAISS identifies the top 10 semantically similar chunks from each uploaded document using SentenceTransformer embeddings.

### Stage 2: Cross-Encoder Reranking

A CrossEncoder evaluates the retrieved candidates against the user's question and selects the top 5 most relevant chunks.

### Stage 3: Contextual Generation

The selected chunks are incorporated into the prompt and provided to the local LLM.

The generated response is streamed back to the frontend together with document citations.

This approach is designed to:

- Reduce irrelevant context.
- Improve retrieval relevance.
- Reduce unnecessary prompt size.
- Support grounded answer generation.
- Improve source traceability.

## 🔐 Privacy

The application is designed to run locally.

| Component | Processing |
|---|---|
| PDF extraction | Local |
| Embedding generation | Local |
| Vector search | Local |
| Cross-encoder reranking | Local |
| LLM inference | Local via Ollama |

No external LLM API is required.

An internet connection may be necessary during initial setup to download dependencies and model weights.

This approach makes the project useful for documents that users may not want to send to third-party AI services.

## ⚙️ Installation

### Prerequisites

Make sure you have the following installed:

- Python 3.14 (tested version).
- Node.js and npm.
- Git.
- [Ollama](https://ollama.com/).
- Sufficient RAM to run the local language model.

### 1. Clone the Repository

```bash
git clone https://github.com/tomasruano/ai-study-career-copilot.git

cd ai-study-career-copilot
```

### 2. Set Up the Local LLM

Download the Llama 3.2 3B model:

```bash
ollama pull llama3.2:3b
```

Make sure Ollama is running before starting the application.

To test the model:

```bash
ollama run llama3.2:3b
```

### 3. Set Up the Backend

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment.

**Windows (Command Prompt):**

```bash
venv\Scripts\activate
```

**Windows (PowerShell):**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

The backend will be available at:

```text
http://localhost:8000
```

### 4. Set Up the Frontend

Open a new terminal from the project root:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

The frontend will be available at:

```text
http://localhost:5173
```

### 5. Launch the Application

Make sure the following services are running:

- Ollama.
- FastAPI backend.
- React frontend.

Open `http://localhost:5173` in your browser.

Upload a PDF document and start asking questions.

## 💡 Example Workflow

1. Upload one or more PDF documents.
2. The backend extracts and chunks the document text.
3. Embeddings are generated and indexed using FAISS.
4. The user submits a question.
5. FAISS retrieves relevant candidate chunks.
6. The CrossEncoder reranks the retrieved candidates.
7. The top 5 chunks are provided to Llama 3.2.
8. The generated answer is streamed to the frontend with document citations.

### Example Use Cases

**Students**

- Summarize academic documents.
- Understand complex concepts.
- Prepare for exams.
- Explore course materials.

**Professionals**

- Query technical documentation.
- Explore professional development resources.
- Retrieve information from reports.
- Analyze career-related documents.

**AI Developers**

- Explore local RAG architectures.
- Experiment with semantic retrieval.
- Study cross-encoder reranking.
- Understand local LLM integration.

## ⚠️ Limitations

This project is under active development.

- Answer quality depends on the uploaded documents and retrieval relevance.
- Local inference performance depends on available hardware.
- Generated responses may contain inaccuracies.
- Scanned PDFs may require OCR support.
- Citations should be checked against the original documents.
- The [retrieval benchmark](backend/evaluation/README.md) covers a small labeled corpus. Full integration tests are planned.
- The application is intended primarily for local use and experimentation.

## 🗺️ Roadmap

### Core Features

- [x] Local RAG pipeline.
- [x] PDF document processing.
- [x] SentenceTransformer embeddings.
- [x] FAISS vector search.
- [x] Cross-encoder reranking.
- [x] Local LLM inference with Ollama.
- [x] Streaming responses.
- [x] Document citations.
- [x] Multiple interaction modes.

### Engineering Improvements

- [x] Automated unit tests.
- [ ] Integration tests.
- [x] GitHub Actions CI.
- [ ] Docker deployment.
- [ ] Improved error handling.
- [ ] Performance benchmarking.
- [x] RAG retrieval evaluation framework (Recall@K and MRR).

### Future Features

- [ ] Support for additional document formats.
- [ ] OCR for scanned PDFs.
- [ ] Configurable embedding models.
- [ ] Support for additional local LLMs.
- [ ] Persistent vector indexes.
- [ ] Improved document management.
- [ ] Multilingual retrieval improvements.

## 📚 Learning Outcomes

This project explores practical concepts in AI engineering and full-stack development:

- Retrieval-Augmented Generation (RAG).
- Semantic search.
- Vector similarity search.
- Transformer embeddings.
- Cross-encoder reranking.
- Local LLM inference.
- Prompt engineering.
- Context construction.
- FastAPI backend development.
- React frontend development.
- Server-Sent Events (SSE).
- PDF processing.
- API integration.
- Open-source software development.

## 🎯 Project Goal

The goal of AI Study & Career Copilot is to explore how local AI systems can combine document retrieval, semantic search, reranking, and language model generation while maintaining control over user data.

The project also serves as an educational resource for developers interested in understanding and experimenting with end-to-end RAG applications.

## 🤝 Contributing

Contributions are welcome!

There are several ways to help improve the project:

- Report bugs.
- Suggest new features.
- Improve documentation.
- Add automated tests.
- Improve retrieval and reranking.
- Improve frontend usability.
- Optimize local inference.
- Improve accessibility and privacy.

Please read the [Contribution Guidelines](CONTRIBUTING.md) before submitting a pull request.

All contributors are expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

If you encounter a problem or have an idea, feel free to open an [issue](https://github.com/tomasruano/ai-study-career-copilot/issues).

## ⭐ Support the Project

If you find this project useful, consider:

- Giving the repository a star.
- Sharing it with other developers.
- Providing constructive feedback.
- Reporting bugs.
- Contributing improvements.

Community feedback helps guide the project's development.

## 👨‍💻 Author

**Tomás Ruano Alzarría**

GitHub: [@tomasruano](https://github.com/tomasruano)

## 📄 License

This project is licensed under the MIT License.

See the [LICENSE](LICENSE) file for more information.

---

<p align="center">
  Open Source · Local AI · Privacy-Focused · RAG
</p>
