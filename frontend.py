import streamlit as st
import requests
import os

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Document Q&A Chatbot", layout="wide")

st.title("📄 Document Q&A Chatbot")
st.markdown("Upload any document and ask questions about it!")

# Sidebar for file upload
with st.sidebar:
    st.header("📁 Document Upload")
    uploaded_file = st.file_uploader("Choose a PDF or TXT file", type=["pdf", "txt"])
    
    if uploaded_file is not None:
        with st.spinner("Processing document..."):
            files = {"file": uploaded_file}
            response = requests.post(f"{API_URL}/upload", files=files)
            
            if response.status_code == 200:
                data = response.json()
                st.success(f"✅ Document uploaded!")
                st.info(f"File: {data['filename']}\nChunks: {data['chunks']}")
            else:
                st.error(f"❌ Error: {response.json()['detail']}")
    
    if st.button("🔄 Clear Database"):
        response = requests.post(f"{API_URL}/reset")
        if response.status_code == 200:
            st.success("Database cleared!")
            st.rerun()

# Check status
try:
    status_response = requests.get(f"{API_URL}/status")
    status = status_response.json()
    
    if status["document_loaded"]:
        st.sidebar.success(f"📌 Current: {status['current_document']}")
    else:
        st.sidebar.warning("No document loaded")
except:
    st.sidebar.error("Backend not running")

# Chat interface
st.markdown("---")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    if message["role"] == "user":
        st.chat_message("user").write(message["content"])
    else:
        st.chat_message("assistant").write(message["content"])

# User input
if prompt := st.chat_input("Ask a question about your document..."):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)
    
    # Get response from backend
    with st.spinner("Thinking..."):
        try:
            response = requests.post(
                f"{API_URL}/ask",
                params={"question": prompt}
            )
            
            if response.status_code == 200:
                data = response.json()
                answer = data["answer"]
                st.session_state.messages.append({"role": "assistant", "content": answer})
                st.chat_message("assistant").write(answer)
                
                # Show sources
                with st.expander("📚 Source Documents"):
                    for doc in data["source_docs"]:
                        st.caption(doc)
            else:
                error_msg = response.json()["detail"]
                st.error(f"Error: {error_msg}")
                
        except Exception as e:
            st.error(f"Connection error: {str(e)}")

st.markdown("---")
st.caption("💡 Tip: For best results, upload PDFs with clear text and ask specific questions")
