# 📄 Document Q&A RAG Application

A professional-grade **Retrieval-Augmented Generation (RAG)** application that enables users to upload documents and ask intelligent questions about them. Built with LangChain, ChromaDB, Ollama, and Streamlit—completely free and open-source.

## 🎯 Features

- **Document Upload** – Support for PDF and TXT files
- **Intelligent Q&A** – Ask specific questions about document content
- **Accurate Information Retrieval** – Extract precise details (pricing, specifications, etc.)
- **Vector Search** – ChromaDB embeddings for semantic similarity matching
- **Local LLM** – Ollama with Mistral for completely offline operation
- **Chat History** – Streamlit UI maintains conversation context
- **Source Attribution** – Shows which document chunks were used for answers
- **Zero Dependencies** – No cloud APIs, no subscriptions, completely free

## 🛠 Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend** | FastAPI | RESTful API with async support |
| **Frontend** | Streamlit | Minimal, interactive UI |
| **Vector Database** | ChromaDB | Embedded vector storage |
| **Embeddings** | Sentence-Transformers | Local embeddings (HuggingFace) |
| **LLM** | Ollama + Mistral | Free local language model |
| **Orchestration** | LangChain | RAG pipeline management |
| **Document Processing** | PyPDF, Python-Docx | Multi-format file support |

## 📋 Requirements

- Python 3.10+
- Ollama (runs locally)
- 8GB+ RAM recommended
- 20GB+ disk space (for models)

## 🚀 Installation

### Step 1: Clone or Create Project

mkdir document-qa-app
cd document-qa-app


### Step 2: Create Virtual Environment
python3.10 -m venv venv
source venv/bin/activate # On Windows: venv\Scripts\activate


### Step 3: Install Dependencies

Create `requirements.txt` with the following content:
langchain==0.0.352
langchain-community==0.0.10
chromadb==0.4.22
sentence-transformers==2.5.0
huggingface-hub==0.19.4
ollama==0.1.0
fastapi==0.103.2
uvicorn==0.24.0
python-multipart==0.0.6
pypdf==3.17.0
pydantic==2.4.2
torch==2.0.1
transformers==4.35.2
streamlit==1.28.1
requests==2.31.0


Then install:

pip install -r requirements.txt

### Step 4: Install Ollama

**macOS:**
brew install ollama

**Linux:**
curl https://ollama.ai/install.sh | sh

**Windows (WSL2):**
curl https://ollama.ai/install.sh | sh

Or download from [ollama.ai](https://ollama.ai)

### Step 5: Pull LLM Model

ollama pull mistral

This downloads the Mistral model (~4GB). Alternative faster model:
ollama pull neural-chat

## 📁 Project Structure

document-qa-app/
├── app.py # FastAPI backend
├── frontend.py # Streamlit UI
├── requirements.txt # Python dependencies
├── README.md # This file
├── uploaded_files/ # User uploaded documents (auto-created)
└── chroma_db/ # Vector database storage (auto-created)



## ▶️ Running the Application

You need to run **two services** simultaneously:

### Terminal 1: Start FastAPI Backend

source venv/bin/activate # If not already activated
python app.py


Expected output:
INFO: Uvicorn running on http://0.0.0.0:8000


### Terminal 2: Start Streamlit Frontend
source venv/bin/activate # If not already activated
streamlit run frontend.py


Expected output:
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501

### Background: Ollama Server

Ollama runs as a background service (usually auto-started). Verify it's running:

curl http://localhost:11434/api/tags
ollama serve

---

## 💡 Usage

1. **Open Browser** – Navigate to `http://localhost:8501`

2. **Upload Document** – Use sidebar to upload PDF or TXT file
   - Wait for processing (chunking + embedding)
   - See confirmation with file info

3. **Ask Questions** – Type questions in chat box
   - Questions are converted to embeddings
   - Similar document chunks are retrieved
   - LLM generates answer using retrieved context
   - Sources shown in expandable section

4. **Clear Database** – Use "Clear Database" button to remove all files

## 🔄 How RAG Works

User uploads PDF
↓
Extract & chunk text (RecursiveCharacterTextSplitter)
↓
Generate embeddings (Sentence-Transformers)
↓
Store in ChromaDB (vector index)
↓
User asks question
↓
Embed question using same model
↓
Search ChromaDB for similar chunks (k=3)
↓
LangChain constructs prompt with retrieved context
↓
Send to Ollama (Mistral LLM)
↓
LLM generates answer grounded in document
↓
Display answer + sources to user

