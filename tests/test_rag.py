import pytest
from langchain_core.documents import Document
from rag.retriever import HybridRetriever
from rag.reranker import Reranker
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from mcp_servers.rag_server import rag_search
import os
import pickle

@pytest.fixture(scope="module", autouse=True)
def setup_dummy_index():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    persist_dir = os.path.join(base_dir, "vectorstore", "db_faiss")
    os.makedirs(persist_dir, exist_ok=True)
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    docs = [
        Document(page_content="The quantum computing revenue hit 4 million dollars.", metadata={"source": "dummy_doc", "page": 1}),
        Document(page_content="Apples are a great source of fiber.", metadata={"source": "dummy_doc", "page": 2})
    ]
    
    db = FAISS.from_documents(docs, embeddings)
    db.save_local(persist_dir)
    
    bm25_data_path = os.path.join(base_dir, "vectorstore", "bm25_docs.pkl")
    with open(bm25_data_path, "wb") as f:
        pickle.dump(docs, f)

def test_rag_retrieval_and_rerank():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    vector_dir = os.path.join(base_dir, "vectorstore", "db_faiss")
    
    retriever = HybridRetriever(persist_dir=vector_dir)
    results = retriever.search("quantum computing revenue")
    
    assert len(results) > 0
    assert "4 million" in results[0].page_content.lower()

    reranker = Reranker()
    best_results = reranker.rerank("quantum computing revenue", results, top_k=1)
    
    assert len(best_results) == 1
    assert "4 million" in best_results[0].page_content.lower()

def test_rag_mcp_server():
    results = rag_search("quantum computing revenue", k=1)
    assert isinstance(results, list)
    assert len(results) == 1
    assert "4 million" in results[0]["content"].lower()
