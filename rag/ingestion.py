import os
import glob
import pickle
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

def ingest_documents(data_dir="data", persist_dir="vectorstore/db_faiss"):
    os.makedirs(persist_dir, exist_ok=True)
    pdf_files = glob.glob(os.path.join(data_dir, "**/*.pdf"), recursive=True)
    
    if not pdf_files:
        print(f"No PDFs found in {data_dir}. Ensure documents are placed there.")
        return False
        
    docs = []
    for f in pdf_files:
        loader = PyPDFLoader(f)
        docs.extend(loader.load())
        
    print(f"Loaded {len(docs)} pages from {len(pdf_files)} PDFs.")
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    splits = text_splitter.split_documents(docs)
    print(f"Created {len(splits)} chunks.")
    
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    db = FAISS.from_documents(splits, embeddings)
    db.save_local(persist_dir)
    
    # Save standard chunks for BM25
    bm25_data_path = os.path.join(os.path.dirname(persist_dir), "bm25_docs.pkl")
    with open(bm25_data_path, "wb") as f:
        pickle.dump(splits, f)
        
    print(f"Saved FAISS index to {persist_dir} and chunks to {bm25_data_path}.")
    return True
