from mcp.server.fastmcp import FastMCP
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from rag.retriever import HybridRetriever
from rag.reranker import Reranker

mcp = FastMCP("RAGSearch")
retriever = None
reranker = None

@mcp.tool()
def rag_search(query: str, k: int = 3) -> list[dict]:
    """
    Hybrid semantic + keyword search over user-uploaded documents.
    Returns: list of {source, page, content}
    """
    global retriever, reranker
    if retriever is None:
        retriever = HybridRetriever()
    if reranker is None:
        reranker = Reranker()
        
    docs = retriever.search(query, k=k*2)
    best_docs = reranker.rerank(query, docs, top_k=k)
    
    results = []
    for doc in best_docs:
        results.append({
            "source": doc.metadata.get("source", "unknown"),
            "page": doc.metadata.get("page", 0),
            "content": doc.page_content
        })
    return results

if __name__ == "__main__":
    mcp.run(transport='stdio')
