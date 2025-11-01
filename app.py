from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma
from langchain.llms import Ollama
from langchain.chains import RetrievalQA
import shutil
import os
from pathlib import Path

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
vector_store = None
qa_chain = None
current_doc = None

# Directory setup
UPLOAD_DIR = "uploaded_files"
CHROMA_DIR = "chroma_db"
Path(UPLOAD_DIR).mkdir(exist_ok=True)

# Initialize embeddings and LLM (runs once)
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
llm = Ollama(model="mistral", base_url="http://localhost:11434")


def load_document(file_path: str):
    """Load document based on file type"""
    if file_path.endswith(".pdf"):
        loader = PyPDFLoader(file_path)
        documents = loader.load()
    elif file_path.endswith(".txt"):
        loader = TextLoader(file_path)
        documents = loader.load()
    else:
        raise ValueError("Unsupported file format. Use PDF or TXT")
    
    return documents


def process_document(documents):
    """Split and embed document"""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
    )
    splits = text_splitter.split_documents(documents)
    
    # Create vector store
    vector_store = Chroma.from_documents(
        documents=splits,
        embedding=embeddings,
        persist_directory=CHROMA_DIR
    )
    vector_store.persist()
    
    return vector_store


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and process document"""
    global vector_store, qa_chain, current_doc
    
    try:
        # Save file
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Load and process
        documents = load_document(file_path)
        vector_store = process_document(documents)
        
        # Create QA chain
        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=vector_store.as_retriever(search_kwargs={"k": 3}),
            return_source_documents=True
        )
        
        current_doc = file.filename
        
        return JSONResponse({
            "status": "success",
            "message": f"Document '{file.filename}' uploaded and processed successfully",
            "filename": file.filename,
            "chunks": len(documents)
        })
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/ask")
async def ask_question(question: str):
    """Ask question about uploaded document"""
    global qa_chain, current_doc
    
    if qa_chain is None:
        raise HTTPException(status_code=400, detail="No document uploaded. Please upload a document first.")
    
    try:
        result = qa_chain({"query": question})
        
        return JSONResponse({
            "status": "success",
            "question": question,
            "answer": result["result"],
            "document": current_doc,
            "source_docs": [doc.metadata.get("source", "Unknown") for doc in result.get("source_documents", [])]
        })
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/status")
async def get_status():
    """Check if document is loaded"""
    return JSONResponse({
        "document_loaded": current_doc is not None,
        "current_document": current_doc
    })


@app.post("/reset")
async def reset_database():
    """Clear loaded document and vector database"""
    global vector_store, qa_chain, current_doc
    
    try:
        if os.path.exists(CHROMA_DIR):
            shutil.rmtree(CHROMA_DIR)
        if os.path.exists(UPLOAD_DIR):
            shutil.rmtree(UPLOAD_DIR)
        
        vector_store = None
        qa_chain = None
        current_doc = None
        
        Path(UPLOAD_DIR).mkdir(exist_ok=True)
        
        return JSONResponse({
            "status": "success",
            "message": "Database reset successfully"
        })
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

