import os
import pickle
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from rank_bm25 import BM25Okapi

class HybridRetriever:
    def __init__(self, persist_dir="vectorstore/db_faiss"):
        self.persist_dir = persist_dir
        self.bm25_data_path = os.path.join(os.path.dirname(persist_dir), "bm25_docs.pkl")
        self.db = None
        self.bm25 = None
        self.chunks = []
        self._load()
        
    def _load(self):
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        if os.path.exists(self.persist_dir) and os.path.exists(os.path.join(self.persist_dir, "index.faiss")):
            self.db = FAISS.load_local(self.persist_dir, embeddings, allow_dangerous_deserialization=True)
        
        if os.path.exists(self.bm25_data_path):
            with open(self.bm25_data_path, "rb") as f:
                self.chunks = pickle.load(f)
            # Tokenize properly for BM25
            tokenized_corpus = [doc.page_content.lower().split() for doc in self.chunks]
            if tokenized_corpus:
                self.bm25 = BM25Okapi(tokenized_corpus)
            
    def search(self, query: str, k: int = 5) -> list:
        results = []
        seen = set()
        
        # Semantic
        if self.db:
            semantic_docs = self.db.similarity_search(query, k=k)
            for d in semantic_docs:
                if d.page_content not in seen:
                    results.append(d)
                    seen.add(d.page_content)
                    
        # Keyword
        if self.bm25 and len(self.chunks) > 0:
            tokenized_query = query.lower().split()
            bm25_docs = self.bm25.get_top_n(tokenized_query, self.chunks, n=k)
            for d in bm25_docs:
                if d.page_content not in seen:
                    results.append(d)
                    seen.add(d.page_content)
                    
        return results
